# Weekly Report Auto Policy v1

## Purpose
This policy defines auto-weekly report governance, outputs, and failure semantics.

## Triggers
- cron
- gh-actions
- runner-schedule

## Outputs
- WEEKLY_REPORT_PATH=artifacts/mswea/weekly/weekly_report_v1.md

## Failure Semantics
- BLOCKED ≠ FAIL
- Auto-weekly failures MUST be reported as BLOCKED without interrupting mainline execution.

## Required Key Lines
- AUTO_WEEKLY=PASS|BLOCKED
- WEEKLY_REPORT_PATH=artifacts/mswea/weekly/weekly_report_v1.md
- NEXT_STEP=use_git_writable_terminal_context
