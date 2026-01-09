#!/usr/bin/env bash
set -euo pipefail

source scripts/guards/_lib/mswea_guard_preamble_v1.sh

echo "TASK_ID=MSWEA-ROADMAP-R6-003"

policy="FAIL"
exit_code=1

doc="docs/mswea/ops/weekly_report_scheduler_runbook_v1.md"
if [ ! -f "$doc" ]; then
  echo "FAIL: missing $doc"
else
  rg -n "cron" "$doc" >/dev/null
  rg -n "LaunchAgent" "$doc" >/dev/null
  rg -n "launchctl" "$doc" >/dev/null
  rg -n "BLOCKED ≠ FAIL" "$doc" >/dev/null
  rg -n "index.lock" "$doc" >/dev/null
  rg -n "use_git_writable_terminal_context" "$doc" >/dev/null
  rg -n "mswea_weekly_report_v1.py" "$doc" >/dev/null

  policy="PASS"
  exit_code=0
fi

echo "POLICY_MSWEA_ROADMAP_R6_003=${policy}"
echo "exit=${exit_code}"
exit "$exit_code"
