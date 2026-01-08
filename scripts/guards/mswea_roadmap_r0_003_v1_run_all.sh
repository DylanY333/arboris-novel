#!/usr/bin/env bash
set -euo pipefail

source scripts/guards/_lib/mswea_guard_preamble_v1.sh

echo "TASK_ID=MSWEA-ROADMAP-R0-003"

policy="FAIL"
exit_code=1

doc="docs/mswea/standards/roadmap_update_rules_v1.md"
if [ ! -f "$doc" ]; then
  echo "FAIL: missing $doc"
else
  rg -n "ChatGPT MUST NOT write ledger" "$doc" >/dev/null
  rg -n "append-only" "$doc" >/dev/null
  rg -n "snapshot is derived" "$doc" >/dev/null
  rg -n "after closeout" "$doc" >/dev/null

  policy="PASS"
  exit_code=0
fi

echo "POLICY_MSWEA_ROADMAP_R0_003=${policy}"
echo "exit=${exit_code}"
exit "$exit_code"
