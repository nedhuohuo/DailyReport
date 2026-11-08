---
description: "Generate a weekly report from Git diffs. Always run diff analysis; AI writes the human-facing body."
---

Load and use the daily-report skill to generate a weekly report from Git diffs.

Canonical plugin command: `/daily-report:dr_weekly`

This command will:
1. Load config from ~/.config/dailyreport/config.json
2. Determine ISO week range (`--week=` / `--date=` / current week)
3. Always run `dr_analyze.py --diff` (never summarize daily reports)
4. AI writes the weekly body from diff facts, then save Markdown following `templates/weekly.md`
5. Save to <vault>/DailyReport/weekly/<YYYY>-W<WW>.md with `source: diff-analysis`
6. If HTML is requested, copy `templates/weekly.html` and replace placeholders only. Do not change the locked `<style>` block.

Host App names are fixed: `zhb-AppShell` is `挚护办`; `zhy-AppShell` and `zhy-ModuleMain` are `挚护易`. Never call a `zhy` host `挚护医`.

Weekly body format:
1. `{reporter}汇报周期: YYYY年M月D日 — YYYY年M月D日`
2. `一、本周总结`
3. `二、本周任务完成情况`：表格罗列事项与完成状态
4. `三、下周工作计划`

Optional parameters:
- `--week=YYYY-Www`
- `--date=YYYY-MM-DD`
- `--level=brief|standard|detailed`
- `--reporter=`
