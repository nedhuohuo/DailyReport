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
2. `一、本周总结`
3. `二、本周任务完成情况`
4. `三、下周工作计划`

Optional parameters:
- `--week=YYYY-Www`
- `--date=YYYY-MM-DD`
- `--level=brief|standard|detailed`
- `--reporter=`
