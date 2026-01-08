#!/usr/bin/env bash
set -euo pipefail

source scripts/guards/_lib/mswea_guard_preamble_v1.sh

echo "TASK_ID=MSWEA-ROADMAP-R0-002"

policy="FAIL"
exit_code=1

doc="docs/mswea/contracts/task_ledger_schema_v1.md"
if [ ! -f "$doc" ]; then
  echo "FAIL: missing $doc"
else
  rg -n "jsonl" "$doc" >/dev/null
  rg -n "append-only" "$doc" >/dev/null
  rg -n "ledger_event_v1" "$doc" >/dev/null
  rg -n "RUN_STARTED" "$doc" >/dev/null
  rg -n "RUN_FINISHED" "$doc" >/dev/null
  rg -n "CLOSEOUT_WRITTEN" "$doc" >/dev/null
  rg -n "POLICY_PACK_WRITTEN" "$doc" >/dev/null
  rg -n "BLOCKED" "$doc" >/dev/null
  rg -n "refs" "$doc" >/dev/null
  rg -n "paths" "$doc" >/dev/null

  policy="PASS"
  exit_code=0
fi

echo "POLICY_MSWEA_ROADMAP_R0_002=${policy}"
echo "exit=${exit_code}"
exit "$exit_code"
