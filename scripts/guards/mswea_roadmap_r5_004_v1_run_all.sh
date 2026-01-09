#!/usr/bin/env bash
set -euo pipefail

source scripts/guards/_lib/mswea_guard_preamble_v1.sh

echo "TASK_ID=MSWEA-ROADMAP-R5-004"

policy="FAIL"
exit_code=1

doc="docs/mswea/ops/weekly_report_runbook_v1.md"
if [ ! -f "$doc" ]; then
  echo "FAIL: missing $doc"
else
  rg -n "Manual trigger" "$doc" >/dev/null
  rg -n "Auto trigger" "$doc" >/dev/null
  rg -n "BLOCKED ≠ FAIL" "$doc" >/dev/null
  rg -n "index.lock" "$doc" >/dev/null
  rg -n "use_git_writable_terminal_context" "$doc" >/dev/null

  policy="PASS"
  exit_code=0
fi

echo "POLICY_MSWEA_ROADMAP_R5_004=${policy}"
echo "exit=${exit_code}"
exit "$exit_code"
