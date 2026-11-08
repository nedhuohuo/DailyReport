---
description: "Optional monthly report. Summarize existing weekly reports only."
allowed-tools: Bash, Read, Write, Glob
---

Load and use the `daily-report` skill to generate a monthly report from existing weeklies.

This command should be exposed by plugin-based tools as `/daily-report:dr_monthly`.

This command will:
1. Load config from `~/.config/dailyreport/config.json`.
2. Determine the current month range.
3. Read weekly reports covering this month.
4. If none exist, stop and ask to generate weeklies first. Do not summarize dailies or run month-scale Git analysis.
5. Save the report to `<vault>/DailyReport/monthly/<YYYY>-<MM>.md`.

Optional parameters:
- `--level=brief|standard|detailed`
