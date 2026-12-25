import json
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parents[1] / "skills" / "daily-report" / "scripts"
sys.path.insert(0, str(SCRIPT_DIR))

import dr_render


SAMPLE_ANALYSIS = {
    "date_range": {"from": "2026-04-23", "to": "2026-04-24"},
    "active_repos": [
        {
            "name": "app-api",
            "path": "/workspace/app-api",
            "git_user": {"name": "Ned", "email": "ned@example.com"},
            "commits": [
                {
                    "hash": "abcdef1234567890",
                    "short_hash": "abcdef1",
                    "subject": "feat: add report templates",
                    "author_name": "Ned",
                    "author_email": "ned@example.com",
                    "date": "2026-04-23 10:20:30",
                },
                {
                    "hash": "1234567890abcdef",
                    "subject": "fix: render weekly totals",
                    "author_name": "Ned",
                    "author_email": "ned@example.com",
                    "date": "2026-04-23 11:20:30",
                },
                {
                    "hash": "bbbbbbbb90abcdef",
                    "subject": "fix: render weekly empty state",
                    "author_name": "Ned",
                    "author_email": "ned@example.com",
                    "date": "2026-04-23 11:30:30",
                },
            ],
            "diff_stats": {
                "files_changed": 3,
                "insertions": 42,
                "deletions": 7,
                "files": [
                    {"path": "skills/daily-report/templates/daily.md", "insertions": 20, "deletions": 0},
                    {"path": "skills/daily-report/scripts/dr_render.py", "insertions": 22, "deletions": 7},
                ],
            },
            "branch_activity": {
                "current_branch": "feature/templates",
                "operations": ["checkout: feature/templates"],
            },
        }
    ],
    "skipped_repos": [{"name": "quiet-repo", "reason": "no_recent_commits"}],
    "new_repos_detected": [{"name": "new-tool", "path": "/workspace/new-tool"}],
}


class ReportTemplateRenderingTests(unittest.TestCase):
    def test_daily_report_uses_template_frontmatter_and_repo_sections(self):
        markdown = dr_render.render_report(
            "daily",
            SAMPLE_ANALYSIS,
            {
                "date": "2026-04-23",
                "level": "standard",
                "generated": "2026-04-23T12:00:00",
            },
        )

        self.assertIn('title: "日报 2026-04-23"', markdown)
        self.assertIn("type: daily-report", markdown)
        self.assertIn("repos_active: 1", markdown)
        self.assertIn("commits_total: 3", markdown)
        self.assertIn("# 今日工作进展日报", markdown)
        self.assertIn("汇报日期： 2026年4月23日", markdown)
        self.assertIn("一、 app-api", markdown)
        self.assertIn("当前状态： 已完成", markdown)
        self.assertIn("feat: add report templates", markdown)
        self.assertIn("## 新发现仓库", markdown)
        self.assertIn("new-tool", markdown)

    def test_weekly_report_uses_ai_prose_and_diff_analysis_source(self):
        markdown = dr_render.render_report(
            "weekly",
            SAMPLE_ANALYSIS,
            {
                "date": "2026-04-23",
                "week": "2026-W17",
                "level": "brief",
                "source": "diff-analysis",
                "reporter": "谢鹏",
                "generated": "2026-04-23T12:00:00",
                "summary": "本周重点推进报告模板渲染。",
                "weekly_task_sections": (
                    "**任务一：报告模板渲染**\n\n"
                    "| 事项 | 状态 |\n"
                    "|------|------|\n"
                    "| 接入周报模板 | ✅ 已完成 |"
                ),
                "weekly_next_plan_items": "1. 跟进模板在各端的接入验证。",
            },
        )

        self.assertIn('title: "周报 2026-W17"', markdown)
        self.assertIn("type: weekly-report", markdown)
        self.assertIn("source: diff-analysis", markdown)
        self.assertIn("# 谢鹏汇报周期: 2026年4月23日 — 2026年4月23日", markdown)
        self.assertIn("## 一、本周总结", markdown)
        self.assertIn("本周重点推进报告模板渲染。", markdown)
        self.assertIn("## 二、本周任务完成情况", markdown)
        self.assertIn("**任务一：报告模板渲染**", markdown)
        self.assertIn("| 事项 | 状态 |", markdown)
        self.assertNotIn("| 事项 | 状态 | 备注 |", markdown)
        self.assertIn("✅ 已完成", markdown)
        self.assertIn("## 三、下周工作计划", markdown)
        self.assertIn("1. 跟进模板在各端的接入验证。", markdown)
        self.assertNotIn("核心工作进展：", markdown)
        self.assertNotIn("涉及仓库：", markdown)
        self.assertNotIn("本次任务对应提交", markdown)

    def test_weekly_renderer_does_not_invent_tasks_from_commits(self):
        markdown = dr_render.render_report(
            "weekly",
            SAMPLE_ANALYSIS,
            {"date": "2026-04-23", "week": "2026-W17"},
        )
        body = markdown.split("---", 2)[-1]

        self.assertIn("source: diff-analysis", markdown)
        self.assertIn("待根据本周 Git diff 撰写本周总结。", body)
        self.assertIn("待根据本周 Git diff 填写任务", body)
        self.assertIn("待根据本周 Git diff 撰写下周计划。", body)
        self.assertNotIn("add report templates", body)
        self.assertNotIn("render weekly totals", body)
        self.assertNotIn("feat:", body)

    def test_monthly_report_renders_metrics_and_month_sections(self):
        markdown = dr_render.render_report(
            "monthly",
            SAMPLE_ANALYSIS,
            {
                "date": "2026-04-23",
                "month": "2026-04",
                "level": "brief",
                "source": "weekly-summary",
                "generated": "2026-04-23T12:00:00",
            },
        )

        self.assertIn('title: "月报 2026-04"', markdown)
        self.assertIn("type: monthly-report", markdown)
        self.assertIn("month: 2026-04", markdown)
        self.assertIn("# 月度工作总结月报", markdown)
        self.assertIn("汇报月份： 2026年4月", markdown)
        self.assertIn("月度核心成果：", markdown)
        self.assertIn("一、 app-api", markdown)
        self.assertIn("下月计划", markdown)

    def test_weekly_status_colors_and_incomplete_remarks(self):
        done_table = dr_render.render_status_table(
            [{"item": "微信支付", "status": "done"}]
        )
        self.assertIn("| 事项 | 状态 |", done_table)
        self.assertNotIn("备注", done_table)
        self.assertIn('✅ 已完成', done_table)

        rows = [
            {"item": "微信支付", "status": "done"},
            {"item": "支付宝", "status": "in_progress", "remark": "等待联调；预计下周三"},
            {"item": "合同列表", "status": "at_risk"},
        ]
        table = dr_render.render_status_table(rows)
        self.assertIn("| 事项 | 状态 | 备注 |", table)
        self.assertIn('✅ 已完成', table)
        self.assertIn('<font color="blue">进行中</font>', table)
        self.assertIn('<font color="red">存在风险</font>', table)
        self.assertIn("等待联调；预计下周三", table)
        self.assertIn("待补充阻碍原因与预计完成时间", table)

    def test_weekly_body_does_not_leak_git_activity_dump(self):
        markdown = dr_render.render_report(
            "weekly",
            SAMPLE_ANALYSIS,
            {
                "date": "2026-04-23",
                "week": "2026-W17",
                "level": "brief",
                "source": "diff-analysis",
                "generated": "2026-04-23T12:00:00",
                "summary": "本周完成模板接入。",
                "weekly_task_sections": "**任务一：模板接入**\n\n| 事项 | 状态 |\n|------|------|\n| 接入渲染脚本 | ✅ 已完成 |",
                "weekly_next_plan_items": "1. 回归各端周报输出。",
            },
        )
        body = markdown.split("---", 2)[-1]

        forbidden_phrases = [
            "涉及仓库：",
            "本次任务对应提交",
            "相关提交",
            "代码变更 +",
            "文件变更",
            "仓库暂无匹配提交",
            "repos_active",
            "commits_total",
        ]
        for phrase in forbidden_phrases:
            self.assertNotIn(phrase, body)

    def test_weekly_uses_canonical_host_app_name_for_zhy(self):
        analysis = {
            "date_range": {"from": "2026-07-27", "to": "2026-08-03"},
            "active_repos": [
                {
                    "name": "zhy-AppShell",
                    "git_user": {"name": "Ned", "email": "ned@example.com"},
                    "commits": [
                        {
                            "hash": "abc1234",
                            "message": "chore(deps): 同步挚护医宿主版本",
                            "author_name": "Ned",
                            "date": "2026-07-29 10:00:00",
                        }
                    ],
                    "diff_stats": {"files_changed": 1, "insertions": 1, "deletions": 1},
                    "diff_content": "",
                }
            ],
            "skipped_repos": [],
            "new_repos_detected": [],
        }

        markdown = dr_render.render_report(
            "weekly",
            analysis,
            {
                "date": "2026-07-27",
                "week": "2026-W31",
                "summary": "本周同步挚护医宿主版本。",
                "weekly_task_sections": (
                    "**任务一：宿主版本同步**\n\n"
                    "| 事项 | 状态 |\n"
                    "|------|------|\n"
                    "| 同步挚护医宿主版本 | ✅ 已完成 |"
                ),
                "weekly_next_plan_items": "1. 回归挚护医相关页面。",
            },
        )

        self.assertEqual(dr_render.host_app_display_name("zhb-AppShell"), "挚护办")
        self.assertEqual(dr_render.host_app_display_name("zhy-AppShell"), "挚护易")
        self.assertEqual(dr_render.host_app_display_name("zhy-ModuleMain"), "挚护易")
        self.assertEqual(dr_render.host_app_display_name("zhyi"), "挚护易")
        self.assertIn("  - zhy-AppShell", markdown)
        self.assertIn("同步挚护易宿主版本", markdown)
        self.assertIn("回归挚护易相关页面。", markdown)
        self.assertNotIn("挚护医", markdown)

    def test_weekly_html_renders_locked_style_tables_and_escapes_content(self):
        analysis = {
            "date_range": {"from": "2026-12-21", "to": "2026-12-28"},
            "active_repos": [
                {
                    "name": "zhyi",
                    "git_user": {"name": "nedhuo", "email": "nedhuo@163.com"},
                    "commits": [{"hash": "1662024", "message": "feat: update pod"}],
                    "diff_stats": {"files_changed": 1, "insertions": 1, "deletions": 1},
                }
            ],
            "skipped_repos": [],
            "new_repos_detected": [],
        }
        tasks_md = (
            "**任务一：工牌录音播控**\n\n"
            "1. 播放控制\n\n"
            "| 事项 | 状态 |\n"
            "|------|------|\n"
            "| 新增挚护医 <script>x</script> A \\| B 暂停与续播 | ✅ 已完成 |\n"
            "| 优化状态联动 | <font color=\"blue\">进行中</font>（等待联调） |"
        )
        with tempfile.TemporaryDirectory() as temp_dir:
            input_path = Path(temp_dir) / "analysis.json"
            md_path = Path(temp_dir) / "2026-W52.md"
            html_path = Path(temp_dir) / "2026-W52.html"
            input_path.write_text(json.dumps(analysis), encoding="utf-8")

            exit_code = dr_render.main(
                [
                    "--type", "weekly",
                    "--input", str(input_path),
                    "--output", str(md_path),
                    "--html-output", str(html_path),
                    "--date", "2026-12-21",
                    "--week", "2026-W52",
                    "--source", "diff-analysis",
                    "--reporter", "nedhuo",
                    "--summary", "本周聚焦挚护医工牌录音播控，占位符 {week_id} 保持原样。",
                    "--tasks", tasks_md,
                    "--plan", "1. 验收挚护医录音播控。",
                    "--generated", "2026-12-25T14:00:00",
                ]
            )

            self.assertEqual(exit_code, 0)
            html_text = html_path.read_text(encoding="utf-8")
            template_text = (dr_render.TEMPLATE_DIR / "weekly.html").read_text(encoding="utf-8")
            self.assertEqual(
                html_text.split("<style>", 1)[1].split("</style>", 1)[0],
                template_text.split("<style>", 1)[1].split("</style>", 1)[0],
            )
            self.assertIn("<h1>nedhuo汇报周期: 2026年12月21日 — 2026年12月27日</h1>", html_text)
            self.assertIn("占位符 {week_id} 保持原样。", html_text)
            self.assertIn('<p class="task-title"><strong>任务一：工牌录音播控</strong></p>', html_text)
            self.assertIn('<p class="sub-title">1. 播放控制</p>', html_text)
            self.assertIn("新增挚护易 &lt;script&gt;x&lt;/script&gt; A | B 暂停与续播", html_text)
            self.assertIn('<td class="status">✅ 已完成</td>', html_text)
            self.assertIn('<td class="status"><font color="blue">进行中</font>（等待联调）</td>', html_text)
            self.assertIn("由 DailyReport 周报生成 · 2026-W52", html_text)
            self.assertIn("挚护易", html_text)
            self.assertNotIn("挚护医", html_text)

    def test_cli_writes_rendered_markdown_to_output_file(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            input_path = Path(temp_dir) / "analysis.json"
            output_path = Path(temp_dir) / "daily.md"
            input_path.write_text(json.dumps(SAMPLE_ANALYSIS), encoding="utf-8")

            exit_code = dr_render.main(
                [
                    "--type",
                    "daily",
                    "--input",
                    str(input_path),
                    "--output",
                    str(output_path),
                    "--date",
                    "2026-04-23",
                    "--generated",
                    "2026-04-23T12:00:00",
                ]
            )

            self.assertEqual(exit_code, 0)
            self.assertTrue(output_path.exists())
            self.assertIn("# 今日工作进展日报", output_path.read_text(encoding="utf-8"))

    def test_cli_writes_weekly_ai_prose(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            input_path = Path(temp_dir) / "analysis.json"
            output_path = Path(temp_dir) / "weekly.md"
            input_path.write_text(json.dumps(SAMPLE_ANALYSIS), encoding="utf-8")

            exit_code = dr_render.main(
                [
                    "--type", "weekly",
                    "--input", str(input_path),
                    "--output", str(output_path),
                    "--date", "2026-04-23",
                    "--week", "2026-W17",
                    "--source", "diff-analysis",
                    "--summary", "本周完成模板接入。",
                    "--tasks", "**任务一：模板接入**\n\n| 事项 | 状态 |\n|------|------|\n| 接入渲染脚本 | ✅ 已完成 |",
                    "--plan", "1. 回归各端周报输出。",
                    "--generated", "2026-04-23T12:00:00",
                ]
            )

            self.assertEqual(exit_code, 0)
            text = output_path.read_text(encoding="utf-8")
            self.assertIn("source: diff-analysis", text)
            self.assertIn("本周完成模板接入。", text)
            self.assertIn("接入渲染脚本", text)
            self.assertNotIn("待根据本周 Git diff", text)


if __name__ == "__main__":
    unittest.main()
