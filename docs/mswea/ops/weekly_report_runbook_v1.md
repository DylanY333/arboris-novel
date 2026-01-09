# Weekly Report Runbook v1

## Manual trigger
Run the weekly report on demand:

- python3 scripts/tools/mswea_weekly_report_v1.py

## Auto trigger
Use the scheduler adapter to emit the cron line and optionally run immediately.

- python3 scripts/tools/mswea_weekly_scheduler_v1.py --now 2025-01-08T09:00:00Z
- python3 scripts/tools/mswea_weekly_scheduler_v1.py --now 2025-01-08T09:00:00Z --run

## BLOCKED troubleshooting
BLOCKED ≠ FAIL

Common blockers and fixes:
- permissions: use_git_writable_terminal_context
- timezone: ensure MSWEA_NOW uses an ISO8601 value with timezone
- index.lock: close stray git processes and remove stale .git/index.lock
