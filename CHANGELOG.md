# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added
- Support multiple workspace roots through `workspace_roots`, so one config can scan both Android and iOS project directories
- Support locked-style weekly HTML rendering directly in `dr_render.py` via `--html-output`
- Support `zhyi` (iOS) → `挚护易` canonical host name mapping and cross-platform task merging rules
- Document Antigravity installation path (`~/.gemini/config/skills/daily-report`) and weekly rules for net-delivery reporting, truncated diff follow-up, done vs in-progress boundaries, de-jargonized prose, and lightweight next-week plan drafts

### Changed
- `dr_scan.py --workspace` can be repeated; `--detect-new` scans every configured workspace root
- `dr_analyze.py` discovers new repositories across all configured workspace roots
- `dr_analyze.py` scans `--branches --remotes` with local-midnight timezone boundaries instead of `--all`, excluding checkpoints, stashes, and reset/dangling commits
- `dr_analyze.py` and `dr_common.py` skip noisy iOS project/Pod files (`*.pbxproj`, `*.podspec.json`, `*.xcworkspacedata`, `*.xcscheme`, `Pods/*`) in default diff filters, and `pre_screen_repos` takes the newest mtime across `COMMIT_EDITMSG` and `logs/HEAD`
- Weekly task rows must begin with `新增`, `优化`, or `修复` in the sentence body, without a colon
- Unify weekly status color rules across all docs (`✅ 已完成` without green font) and default weekly generation to output both Markdown and locked HTML

## [1.0.0] - 2026-04-08

### Added
- Initial release of DailyReport skill
- Support for generating daily, weekly, and monthly reports from Git activity
- Slash commands: `/dr_init`, `/dr_daily`, `/dr_weekly`, `/dr_monthly`, `/dr_status`
- Python scripts for repository scanning (`dr_scan.py`) and analysis (`dr_analyze.py`)
- Obsidian-compatible Markdown output
- Configuration management via `~/.config/dailyreport/config.json`
- Multi-repository support with per-repo Git user binding
- Three detail levels: brief, standard, detailed
- Token-efficient reporting strategy (weekly/monthly summarize existing reports)

### Features
- **Repository Discovery**: Automatically scan workspace to find Git repositories
- **Git Activity Analysis**: Collect commits, diff stats, and branch activity
- **AI-Powered Summarization**: Generate human-readable reports from Git data
- **Obsidian Integration**: Output compatible with Obsidian vault structure
- **Incremental Updates**: Detect and add new repositories without losing existing config

### Technical
- SKILL.md with dual-trigger mechanism (keyword matching + slash commands)
- Python 3.11+ compatibility
- Read-only Git operations (safety-first design)
- Support for both Codex and Qoder AI tools

## [1.1.0] - 2026-04-08

### Added
- Plugin manifests for Claude Code (`.claude-plugin/plugin.json`) and Cursor (`.cursor-plugin/plugin.json`)
- Plugin-level command entrypoints for `dr_init`, `dr_daily`, `dr_weekly`, `dr_monthly`, and `dr_status`
- Codex installation guide under `.codex/INSTALL.md`

### Changed
- Moved the DailyReport skill to `skills/daily-report/`
- Updated slash-command documentation to use namespaced plugin commands such as `/daily-report:dr_daily`
- Clarified that Codex support is skill-based and slash-command menu support is not guaranteed

### Fixed
- Added `commands` array to `.claude-plugin/plugin.json` so Claude Code can discover slash commands from the plugin manifest
- Replaced non-standard `disable-model-invocation: true` frontmatter with `allowed-tools: Bash, Read, Write, Glob` in all five command files

## [1.1.1] - 2026-04-08

### Changed
- `dr_analyze.py` now falls back to dynamic repository discovery from `workspace_root` when `repositories` is empty
- Repository pre-screening now prefers `.git/COMMIT_EDITMSG` mtime and falls back to `.git/logs/HEAD`
- Multi-repository analysis now runs in parallel with `ThreadPoolExecutor(max_workers=8)`
- Daily report documentation now requires vault path validation during `/daily-report:dr_init`
- Report template documentation now standardizes frontmatter fields for Dataview-friendly statistics

### Fixed
- Deduplicated commits by full SHA when `git log` can surface the same commit multiple times across branch views
- Synced README, skill docs, command docs, and config docs with the current command behavior and report schema

## [0.1.0] - 2026-04-07

### Added
- Project initialization
- Basic skill structure with SKILL.md
- Initial script scaffolding
