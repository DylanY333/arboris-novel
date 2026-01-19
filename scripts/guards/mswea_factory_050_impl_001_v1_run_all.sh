#!/usr/bin/env bash
set -euo pipefail

source scripts/guards/_lib/mswea_guard_preamble_v1.sh

echo "TASK_ID=FACTORY-050-IMPL-001"

policy="FAIL"
exit_code=1

if python3 -m pytest -q -o addopts= tools/mswea/tests/test_mswea_factory_make_patch_and_ready_v2.py; then
  if rg -n "FACTORY_ROOT_RESOLVED=|READY_JSON_PATH=|PATCH_PATH=|RESULT=PASS|REASON_CODE=OK" scripts/tools/mswea_factory_make_patch_and_ready_v2.py >/dev/null; then
    policy="PASS"
    exit_code=0
  fi
fi

echo "POLICY_FACTORY_050_IMPL_001=${policy}"
echo "exit=${exit_code}"
exit "${exit_code}"
