---
description: "Generate a weekly report from Git diffs. Always run diff analysis; AI writes the human-facing body."
allowed-tools: Bash, Read, Write, Glob
---

Load and use the `daily-report` skill to generate a weekly report from Git diffs.

This command should be exposed by plugin-based tools as `/daily-report:dr_weekly`.

This command will:
1. Load config from `~/.config/dailyreport/config.json`.
2. Determine the ISO week (`--week=` / `--date=` / current week).
3. Always run `dr_analyze.py --diff`. Do not read daily reports as the weekly source.
4. AI writes the body from diff facts.
5. Save to `<vault>/DailyReport/weekly/<YYYY>-W<WW>.md` with `source: diff-analysis`.
6. If HTML is requested, copy `skills/daily-report/templates/weekly.html` and replace placeholders only. Do not change the locked `<style>` block.

Use canonical host App names: `zhb-AppShell` is `挚护办`; `zhy-AppShell` and `zhy-ModuleMain` are `挚护易`. Never call a `zhy` host `挚护医`.

Weekly body format:
1. `{reporter}汇报周期: YYYY年M月D日 — YYYY年M月D日`
2. `一、本周总结`：一段 3 到 5 句。第一句只点出 2 到 4 块工作，之后每块一句，只写结果。不要把任务表逐行缩写进来，不要复述表格里的分项、阈值、格式和边界情况。禁止短句连排。
3. `二、本周任务完成情况`：表格罗列事项与完成状态。每一行以 `新增`、`优化` 或 `修复` 起句，直接写入正文，不加冒号。
4. `三、下周工作计划`

Optional parameters:
- `--week=YYYY-Www`
- `--date=YYYY-MM-DD`
- `--level=brief|standard|detailed`
- `--reporter=`
