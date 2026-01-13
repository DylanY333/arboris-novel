#!/usr/bin/env bash
set -euo pipefail

echo "TASK_ID=FACTORY-074-IMPL-001"

policy="FAIL"
exit_code=1

if python3 -m pytest -q -o addopts= tools/mswea/tests/test_mswea_factory_guard_execbit_apply_v1.py; then
  policy="PASS"
  exit_code=0
fi

echo "POLICY_FACTORY_074_IMPL_001=${policy}"
echo "exit=${exit_code}"
exit "${exit_code}"
