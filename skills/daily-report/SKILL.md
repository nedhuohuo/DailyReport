---
name: daily-report
description: 'Use when the user asks to generate a weekly report from Git diffs, mentions "/daily-report:dr_weekly" or "/dr_weekly", or wants DailyReport setup via /daily-report:dr_init, /daily-report:dr_status. Optional: daily or monthly reports.'
allowed-tools: Bash, Read, Write, Glob
---

# DailyReport

Generate a human-facing **weekly report** from Git diffs. The only weekly path is:

```text
Git diff JSON → AI fact extraction → merge into product/business tasks → Markdown (+ locked HTML)
```

Do **not** summarize daily reports, skip analysis, or ship commit-message dumps as the weekly body.

## Prerequisites

- Python 3.11+
- Git
- Config: `~/.config/dailyreport/config.json` (create with `/daily-report:dr_init`)

```bash
SKILL_DIR="$(cd "$(dirname "$0")" && pwd)"
# or, if installed as a symlink:
SKILL_DIR="$(dirname "$(readlink -f ~/.agents/skills/daily-report/SKILL.md)" 2>/dev/null || dirname "$(readlink ~/.agents/skills/daily-report/SKILL.md)")"
```

Config fields: `workspace_roots` (legacy: `workspace_root` / `workspace`), `output` / `obsidian_vault`, `repositories`. See [CONFIG.md](references/CONFIG.md).

## Commands

| Command | Role |
|---------|------|
| `/daily-report:dr_weekly` | **Core.** Always analyze `--diff`, then AI writes the weekly report |
| `/daily-report:dr_init` | Setup / append newly discovered repos |
| `/daily-report:dr_status` | Show config |
| `/daily-report:dr_daily` | Optional standalone daily; **never** used as weekly input |
| `/daily-report:dr_monthly` | Optional: summarize existing weeklies only |

## Core Workflow: `/daily-report:dr_weekly`

1. Load `~/.config/dailyreport/config.json`. If missing, tell the user to run `/daily-report:dr_init`.

2. Week range (ISO Monday–Sunday):
   - `--week=YYYY-Www` or `--date=YYYY-MM-DD` selects that week
   - otherwise current ISO week
   - `range = [monday, sunday+1)` for `--from` / `--to`

3. **Always** collect diffs (this is not optional; there is no `--diff` flag on the weekly command):

```bash
python3 "$SKILL_DIR/scripts/dr_analyze.py" \
  --config ~/.config/dailyreport/config.json \
  --from <monday> --to <sunday+1> --diff
```

Parse JSON. Per active repo use `commits`, `diff_stats`, `diff_content`, `branch_activity`. Newly detected repos in `new_repos_detected` must be included in analysis (the script already merges them). Mention them only as metadata, not as the weekly story.

4. **AI writes the body.** Do not call `dr_render.py` to invent tasks from commit subjects. Commit messages are hints. Diff paths and code/layout/API names are evidence.

   Pipeline:

   ```text
   Git diff → extract many facts → detailed task list → merge into 任务一/二/三 → weekly Markdown
   ```

5. Write `<vault>/DailyReport/weekly/<YYYY>-W<WW>.md` following `templates/weekly.md`:
   `{汇报人}汇报周期` → `一、本周总结` → `二、本周任务完成情况` → `三、下周工作计划`.

   Frontmatter `source` must be `diff-analysis`.

   Optional helper (frontmatter/header only; pass AI prose in):

```bash
python3 "$SKILL_DIR/scripts/dr_render.py" \
  --type weekly \
  --input <analysis.json> \
  --output "<vault>/DailyReport/weekly/<YYYY>-W<WW>.md" \
  --date <monday> \
  --week <YYYY-Www> \
  --source diff-analysis \
  --reporter "<defaults.reporter_name or author>" \
  --summary "<section 一>" \
  --tasks "<section 二 markdown>" \
  --plan "<section 三 markdown>"
```

   If `--summary` / `--tasks` / `--plan` are omitted, the renderer leaves placeholders. **Do not ship placeholders.**

6. HTML: copy `templates/weekly.html`, replace placeholders only. The `<style>` block is locked (`WEEKLY_HTML_STYLE_LOCKED`). Do not invent a layout.

Host App names: `zhb-AppShell` → `挚护办`; `zhy-AppShell` and `zhy-ModuleMain` → `挚护易`. Never call a `zhy` host `挚护医`.

### Weekly quality rules

1. Title: `{汇报人}汇报周期: YYYY年M月D日 — YYYY年M月D日`
2. Body has only those three sections, in that order.
3. Task progress uses tables: 事项 / 状态. Blue = 进行中, `✅ 已完成`, red = 异常/风险. Unfinished items must note blocker + ETA.
4. Body is task/function first, never repository activity.
5. No commit hashes, file counts, insertions/deletions, or “仓库活跃/沉默” in body prose.
6. Do not invent requirement names. If unknown, leave `任务N` title empty and list concrete items.
7. Group related commits into a few themes. Preserve user-facing pages as independent tasks (do not merge 面试管理页面 into generic UI). Each task table has at most 5 rows; merge similar items into summary descriptions. Do not create a task only for host-app dependency version bumps.
8. Every task-table row must begin with `新增`, `优化`, or `修复` as part of the sentence, without a colon. Use `新增` for a capability that did not exist before this week, `优化` for improving existing behavior, and `修复` for correcting a defect. Write it into the body text, for example `新增回答中的工牌转写条目展示`. Do not write `新增：`. If one row merges mixed work, use the primary word, or write both words in the same cell.
9. Reporter: `--reporter` / `defaults.reporter_name`, else first author.
10. **本周总结** is not a compressed task list. See the rules below.

### 本周总结

写给汇报对象，说明本周有哪几块工作、各自的结果。不是任务表的缩写，也不是提交流水账。

- 一段，3 到 5 句。第一句只点出 2 到 4 块工作。
- 之后每块工作一句，只写结果：现在能做什么，或还差什么。结果句里点明本周是新增、优化还是修复。
- 不按任务表逐行改写，不按提交顺序排。
- 表格里的分项、阈值、格式、字段规则、边界情况只留在任务表。
- 图标替换、依赖版本等支撑项不进总结。
- 禁止短句连排，禁止一句对应一条任务。

Forbidden: reading `daily/` as the weekly source; skipping `dr_analyze.py`; treating renderer heuristic output as the report.

## Optional: `/daily-report:dr_daily`

Standalone Git-diff daily. It does **not** feed weekly generation. If asked, run:

```bash
python3 "$SKILL_DIR/scripts/dr_analyze.py" \
  --config ~/.config/dailyreport/config.json \
  --from <date> --to <date+1> --diff
python3 "$SKILL_DIR/scripts/dr_render.py" \
  --type daily --input <analysis.json> \
  --output "<vault>/DailyReport/daily/<YYYY-MM-DD>.md" \
  --date <YYYY-MM-DD> --level <brief|standard|detailed>
```

## Optional: `/daily-report:dr_monthly`

Summarize **existing weekly reports** for the month. Do not summarize dailies. Do not run a month-scale Git analysis as a substitute for missing weeklies — generate the missing weeklies first.

## `/daily-report:dr_init`

First run: ask one or more workspace roots, Obsidian vault (create if missing after confirm), optional default level; scan every root; confirm table; write config; mkdir daily/weekly/monthly.

Re-run: `dr_scan.py --config ~/.config/dailyreport/config.json --detect-new` and append only. Do not remove existing repos.

## `/daily-report:dr_status`

Show workspace roots, vault, repos, recent weekly files.

## Scripts

```bash
python3 "$SKILL_DIR/scripts/dr_analyze.py" \
  --config ~/.config/dailyreport/config.json \
  --from 2026-08-17 --to 2026-08-24 --diff
```

JSON: `date_range`, `active_repos[]`, `skipped_repos[]`, `new_repos_detected[]`.

## Notes

1. Git operations are READ-ONLY. Never modify analyzed repositories.
2. Weekly generation always uses `--diff`. There is no daily-summary path.
3. Per-repo author filter uses bound `git_user.email`, or live git config if missing.
4. Script non-zero exit: report the error; if config is missing, suggest `/daily-report:dr_init`.
5. Report language: `defaults.language` (default `zh-CN`).
