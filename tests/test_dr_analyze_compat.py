import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

SCRIPT_DIR = Path(__file__).resolve().parents[1] / "skills" / "daily-report" / "scripts"
sys.path.insert(0, str(SCRIPT_DIR))

import dr_analyze


class AnalyzeConfigCompatibilityTests(unittest.TestCase):
    def test_normalize_repository_adds_git_user_for_legacy_config(self):
        with patch.object(dr_analyze, "git_config_user", return_value={"name": "Ned", "email": "ned@example.com", "source": "local"}):
            repo = dr_analyze.normalize_repository({"name": "legacy", "path": "/tmp/legacy", "group": "ability"})

        self.assertEqual(repo["git_user"], {"name": "Ned", "email": "ned@example.com"})
        self.assertEqual(repo["git_user_source"], "local")
        self.assertEqual(repo["group"], "ability")

    def test_normalize_repositories_preserves_existing_git_user(self):
        repos = dr_analyze.normalize_repositories([
            {"name": "modern", "path": "/tmp/modern", "git_user": {"name": "A", "email": "a@example.com"}}
        ])

        self.assertEqual(repos[0]["git_user"]["email"], "a@example.com")


class AnalyzeAllRefsTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.repo_path = Path(self.temp_dir.name)
        self._git("init", "-b", "main")
        self._git("config", "user.name", "Ned")
        self._git("config", "user.email", "ned@example.com")

        (self.repo_path / "README.md").write_text("base\n", encoding="utf-8")
        self._git("add", "README.md")
        self._commit("chore: base", "2026-07-01T10:00:00-0700")

        self._git("switch", "-c", "feature/tracking")
        (self.repo_path / "tracking.kt").write_text("val tracked = true\n", encoding="utf-8")
        self._git("add", "tracking.kt")
        self._commit("feat(crm): add tracking", "2026-07-14T10:00:00-0700")
        self._git("switch", "main")

    def tearDown(self):
        self.temp_dir.cleanup()

    def _git(self, *args, env=None):
        subprocess.run(
            ["git", *args],
            cwd=self.repo_path,
            env=env,
            check=True,
            capture_output=True,
            text=True,
        )

    def _commit(self, message, commit_date):
        env = os.environ.copy()
        env["GIT_AUTHOR_DATE"] = commit_date
        env["GIT_COMMITTER_DATE"] = commit_date
        self._git("commit", "-m", message, env=env)

    def test_activity_verification_includes_non_current_branches(self):
        self.assertTrue(
            dr_analyze.verify_repo_activity(
                self.repo_path,
                "ned@example.com",
                "2026-07-13",
                "2026-07-20",
            )
        )

    def test_commit_collection_includes_non_current_branches(self):
        commits = dr_analyze.get_commits(
            self.repo_path,
            "ned@example.com",
            "2026-07-13",
            "2026-07-20",
        )

        self.assertEqual([commit["message"] for commit in commits], ["feat(crm): add tracking"])

    def test_diff_stats_include_non_current_branches(self):
        stats = dr_analyze.get_diff_stats(
            self.repo_path,
            "ned@example.com",
            "2026-07-13",
            "2026-07-20",
        )

        self.assertEqual(stats["files_changed"], 1)
        self.assertEqual(stats["insertions"], 1)
        self.assertEqual(stats["deletions"], 0)
        self.assertEqual(stats["by_type"][".kt"]["files"], 1)

    def test_diff_content_includes_non_current_branches(self):
        content = dr_analyze.get_diff_content(
            self.repo_path,
            "ned@example.com",
            "2026-07-13",
            "2026-07-20",
            [],
        )

        self.assertIn("feat(crm): add tracking", content)
        self.assertIn("tracking.kt", content)

    def test_excludes_checkpoint_and_reset_commits_not_on_any_branch(self):
        self._git("switch", "-c", "feature/abandoned")
        (self.repo_path / "abandoned.swift").write_text("let discarded = true\n", encoding="utf-8")
        self._git("add", "abandoned.swift")
        self._commit("feat(ios): discarded component", "2026-07-15T10:00:00-0700")
        discarded_sha = subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=self.repo_path, text=True
        ).strip()
        # 模拟 Orca checkpoint 引用后将分支回退到 main
        self._git("update-ref", "refs/orca/checkpoints/test/turn-1", discarded_sha)
        self._git("reset", "--hard", "main")

        commits = dr_analyze.get_commits(
            self.repo_path,
            "ned@example.com",
            "2026-07-13",
            "2026-07-20",
        )
        self.assertEqual([c["message"] for c in commits], ["feat(crm): add tracking"])

    def test_monday_midnight_commit_is_not_dropped_by_time_of_day(self):
        self._git("switch", "feature/tracking")
        (self.repo_path / "early.kt").write_text("val early = 1\n", encoding="utf-8")
        self._git("add", "early.kt")
        early_ts = dr_analyze.git_time_boundary("2026-07-13").replace("T00:00:00", "T00:15:00")
        self._commit("feat(early): monday morning commit", early_ts)
        self._git("switch", "main")

        commits = dr_analyze.get_commits(
            self.repo_path,
            "ned@example.com",
            "2026-07-13",
            "2026-07-20",
        )
        messages = [c["message"] for c in commits]
        self.assertIn("feat(early): monday morning commit", messages)

    def test_default_skip_patterns_exclude_ios_project_noise(self):
        for noisy_file in [
            "Example/Pods/Pods.xcodeproj/project.pbxproj",
            "Example/Pods/Local Podspecs/Demo.podspec.json",
            "Example/Pods/Target Support Files/Demo.xcconfig",
            "Pods/Target Support Files/Demo.xcconfig",
            "Demo.xcworkspace/contents.xcworkspacedata",
            "Demo.xcscheme",
        ]:
            self.assertTrue(
                dr_analyze.should_skip_diff_file(noisy_file, dr_analyze.DEFAULT_SKIP_DIFF_PATTERNS),
                f"expected {noisy_file} to be skipped",
            )
        self.assertFalse(
            dr_analyze.should_skip_diff_file("Classes/DemoView.swift", dr_analyze.DEFAULT_SKIP_DIFF_PATTERNS)
        )

    def test_pre_screen_uses_newest_mtime_between_editmsg_and_head_log(self):
        git_dir = self.repo_path / ".git"
        editmsg = git_dir / "COMMIT_EDITMSG"
        head_log = git_dir / "logs" / "HEAD"
        old_ts = dr_analyze.parse_date("2026-07-01").timestamp()
        new_ts = dr_analyze.parse_date("2026-07-15").timestamp()
        os.utime(editmsg, (old_ts, old_ts))
        os.utime(head_log, (new_ts, new_ts))

        active, skipped = dr_analyze.pre_screen_repos(
            [{"name": "demo", "path": str(self.repo_path)}],
            "2026-07-13",
            "2026-07-20",
        )
        self.assertEqual([r["name"] for r in active], ["demo"])
        self.assertEqual(skipped, [])


if __name__ == "__main__":
    unittest.main()

class AnalyzeNewRepoCompatibilityTests(unittest.TestCase):
    def test_workspace_root_supports_legacy_workspace_key(self):
        self.assertEqual(
            dr_analyze.config_workspace_root({"workspace": "/tmp/old", "workspace_root": ""}),
            "/tmp/old",
        )

    def test_workspace_roots_include_multiple_directories(self):
        self.assertEqual(
            dr_analyze.config_workspace_roots({
                "workspace_root": "/tmp/android",
                "workspace_roots": ["/tmp/android", "/tmp/ios"],
            }),
            ["/tmp/android", "/tmp/ios"],
        )

    def test_detect_new_repos_returns_repo_objects_for_legacy_config(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            with patch.object(dr_analyze, "scan_workspace_repos_in_roots", return_value=[
                {"name": "known", "path": f"{temp_dir}/known", "group": ""},
                {"name": "new-api", "path": f"{temp_dir}/new-api", "group": "backend"},
            ]):
                repos = dr_analyze.detect_new_repos_in_workspace({
                    "workspace": temp_dir,
                    "repositories": [{"name": "known", "path": f"{temp_dir}/known"}],
                })

        self.assertEqual(repos, [{"name": "new-api", "path": f"{temp_dir}/new-api", "group": "backend"}])

    def test_detect_new_repos_scans_all_workspace_roots(self):
        with tempfile.TemporaryDirectory() as android_dir, tempfile.TemporaryDirectory() as ios_dir:
            with patch.object(dr_analyze, "scan_workspace_repos_in_roots", return_value=[
                {"name": "android-app", "path": f"{android_dir}/app", "group": "app", "workspace": android_dir},
                {"name": "ios-app", "path": f"{ios_dir}/app", "group": "zhy", "workspace": ios_dir},
            ]) as scan_mock:
                repos = dr_analyze.detect_new_repos_in_workspace({
                    "workspace_roots": [android_dir, ios_dir],
                    "repositories": [{"name": "android-app", "path": f"{android_dir}/app"}],
                })

        scan_mock.assert_called_once()
        self.assertEqual(scan_mock.call_args[0][0], [android_dir, ios_dir])
        self.assertEqual([repo["name"] for repo in repos], ["ios-app"])


class AnalyzeRepositorySelectionTests(unittest.TestCase):
    def test_analysis_repositories_include_new_repos(self):
        with patch.object(dr_analyze, "detect_new_repos_in_workspace", return_value=[
            {"name": "new-module", "path": "/workspace/new-module", "group": "im"}
        ]), patch.object(dr_analyze, "git_config_user", return_value={"name": "Ned", "email": "ned@example.com", "source": "local"}):
            repos, new_repos = dr_analyze.analysis_repositories(
                {"repositories": [{"name": "known", "path": "/workspace/known", "git_user": {"name": "Ned", "email": "ned@example.com"}}]},
                [{"name": "known", "path": "/workspace/known", "git_user": {"name": "Ned", "email": "ned@example.com"}}],
            )

        self.assertEqual([repo["name"] for repo in repos], ["known", "new-module"])
        self.assertEqual(new_repos[0]["name"], "new-module")
