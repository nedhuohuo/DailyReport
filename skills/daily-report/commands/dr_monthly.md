---
description: "Optional monthly report. Summarize existing weekly reports only; do not use dailies or month-scale git analysis as a substitute."
---

Load and use the daily-report skill to generate a monthly report from existing weeklies.

Canonical plugin command: `/daily-report:dr_monthly`

This command will:
1. Load config from ~/.config/dailyreport/config.json
2. Determine current month range
3. Read weekly reports covering this month
4. If none exist, stop and ask to generate weeklies first
5. AI summarizes weeklies into `templates/monthly.md`
6. Save to <vault>/DailyReport/monthly/<YYYY>-<MM>.md with `source: weekly-summary`

Optional parameters:
- `--level=brief|standard|detailed`
