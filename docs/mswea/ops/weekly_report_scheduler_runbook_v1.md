# Weekly Report Scheduler Runbook v1

## Cron schedule plan
Use the schedule plan generator to create a cron line without installing it:

- python3 scripts/tools/mswea_weekly_schedule_plan_v1.py
- cron line MUST run: python3 scripts/tools/mswea_weekly_report_v1.py

## LaunchAgent schedule plan (macOS)
Generate a LaunchAgent plist and load/unload manually:

- python3 scripts/tools/mswea_weekly_install_launchagent_v1.py
- launchctl load artifacts/mswea/schedule/launchagent/mswea_weekly_report_v1.plist
- launchctl unload artifacts/mswea/schedule/launchagent/mswea_weekly_report_v1.plist
- python3 scripts/tools/mswea_weekly_uninstall_launchagent_v1.py

## Verify outputs
Confirm weekly report artifacts exist:

- artifacts/mswea/reports/weekly_report_v1.json
- artifacts/mswea/reports/weekly_report_v1.md

## BLOCKED troubleshooting
BLOCKED ≠ FAIL

Common blockers:
- index.lock: clear stale locks and retry
- permissions: use_git_writable_terminal_context
- env drift: verify repo root and branch before running

## Disable scheduling safely
Remove or comment the cron line, or unload the LaunchAgent:

- launchctl unload artifacts/mswea/schedule/launchagent/mswea_weekly_report_v1.plist
