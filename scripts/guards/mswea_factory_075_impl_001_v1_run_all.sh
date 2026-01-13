#!/usr/bin/env bash
set -euo pipefail

echo "TASK_ID=FACTORY-075-IMPL-001"

policy="FAIL"
exit_code=1

if python3 -m pytest -q -o addopts= tools/mswea/tests/test_mswea_factory_make_patch_and_ready_v3.py; then
  policy="PASS"
  exit_code=0
fi

echo "POLICY_FACTORY_075_IMPL_001=${policy}"
echo "exit=${exit_code}"
exit "${exit_code}"
