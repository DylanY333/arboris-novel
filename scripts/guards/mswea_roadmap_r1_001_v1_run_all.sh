#!/usr/bin/env bash
set -euo pipefail

source scripts/guards/_lib/mswea_guard_preamble_v1.sh

echo "TASK_ID=MSWEA-ROADMAP-R1-001"

policy="FAIL"
exit_code=1

roadmap="docs/mswea/roadmap/roadmap_v1.json"
if [ ! -f "$roadmap" ]; then
  echo "FAIL: missing $roadmap"
else
  python3 -m pytest -q -o addopts= tools/mswea/tests/test_roadmap_loader_v1.py
  policy="PASS"
  exit_code=0
fi

echo "POLICY_MSWEA_ROADMAP_R1_001=${policy}"
echo "exit=${exit_code}"
exit "$exit_code"
