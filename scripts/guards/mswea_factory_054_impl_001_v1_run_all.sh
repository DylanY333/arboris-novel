#!/usr/bin/env bash
set -euo pipefail

source scripts/guards/_lib/mswea_guard_preamble_v1.sh

echo "TASK_ID=FACTORY-054-IMPL-001"

policy="FAIL"
exit_code=1

if python3 -m pytest -q -o addopts= tools/mswea/tests/test_mswea_factory_conflict_packet_v1.py; then
  if rg -n "CONFLICT_PACKET_PATH|NEXT_ACTION" scripts/tools/mswea_factory_conflict_packet_v1.py >/dev/null; then
    policy="PASS"
    exit_code=0
  fi
fi

echo "POLICY_FACTORY_054_IMPL_001=${policy}"
echo "exit=${exit_code}"
exit "${exit_code}"
