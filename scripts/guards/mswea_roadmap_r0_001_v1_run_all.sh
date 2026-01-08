#!/usr/bin/env bash
set -euo pipefail

source scripts/guards/_lib/mswea_guard_preamble_v1.sh

echo "TASK_ID=MSWEA-ROADMAP-R0-001"

policy="FAIL"
exit_code=1

doc="docs/mswea/contracts/roadmap_ssot_schema_v1.md"
if [ ! -f "$doc" ]; then
  echo "FAIL: missing $doc"
else
  rg -n "schema_version: roadmap_v1" "$doc" >/dev/null
  rg -n "modules:" "$doc" >/dev/null
  rg -n "tasks:" "$doc" >/dev/null
  rg -n "status enum:" "$doc" >/dev/null
  rg -n "PLANNED" "$doc" >/dev/null
  rg -n "DOING" "$doc" >/dev/null
  rg -n "DONE" "$doc" >/dev/null
  rg -n "BLOCKED" "$doc" >/dev/null

  policy="PASS"
  exit_code=0
fi

echo "POLICY_MSWEA_ROADMAP_R0_001=${policy}"
echo "exit=${exit_code}"
exit "$exit_code"
