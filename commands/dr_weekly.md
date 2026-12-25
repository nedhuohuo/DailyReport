---
description: "Generate a weekly report from Git diffs. Always run diff analysis; AI writes the human-facing body."
allowed-tools: Bash, Read, Write, Glob
---

Load and use the `daily-report` skill to generate a weekly report from Git diffs.

This command should be exposed by plugin-based tools as `/daily-report:dr_weekly`.

This command will:
1. Load config from `~/.config/dailyreport/config.json`.
2. Determine the ISO week (`--week=` / `--date=` / current week).
3. Always run `dr_analyze.py --diff` (scans `--branches --remotes` with local-midnight boundaries; excludes checkpoints/stashes). Do not read daily reports as the weekly source. If `diff_content` hits the 50KB cap, inspect omitted commits before writing.
4. AI writes the body from diff facts (net final landed state only; merge Android/iOS work on the same capability into one task; translate internal class/file/API names into user-facing wording).
5. Save both `<vault>/DailyReport/weekly/<YYYY>-W<WW>.md` (`source: diff-analysis`) and `<vault>/DailyReport/weekly/<YYYY>-W<WW>.html` (via `dr_render.py --html-output` using locked `templates/weekly.html`). Do not change the locked `<style>` block.

Use canonical host App names: `zhb-AppShell` is `挚护办`; `zhy-AppShell`, `zhy-ModuleMain`, and `zhyi` are `挚护易`. Never call a `zhy` host `挚护医`.

Weekly body format:
1. `{reporter}汇报周期: YYYY年M月D日 — YYYY年M月D日`
2. `一、本周总结`：一段 3 到 5 句。第一句只点出 2 到 4 块工作，之后每块一句，只写结果。不要把任务表逐行缩写进来，不要复述表格里的分项、阈值、格式和边界情况。禁止短句连排。
3. `二、本周任务完成情况`：表格罗列事项与完成状态（`✅ 已完成` 不用绿色、`<font color="blue">进行中</font>`、`<font color="red">存在风险</font>`）。每一行以 `新增`、`优化` 或 `修复` 起句，直接写入正文，不加冒号。单个任务最多 5 行；未完成项先向用户确认阻碍与预计时间，禁止编造 ETA。
4. `三、下周工作计划`：轻量草稿（用户通常会手动补充/改写），仅列 2 到 4 条由本周收尾或验收派生的保守建议，禁止编造未确认排期或带入已回退项。

Optional parameters:
- `--week=YYYY-Www`
- `--date=YYYY-MM-DD`
- `--level=brief|standard|detailed`
- `--reporter=`
