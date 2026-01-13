#!/usr/bin/env bash
set -euo pipefail

echo "TASK_ID=FACTORY-076-IMPL-001"

policy="FAIL"
exit_code=1

if python3 -m pytest -q -o addopts= tools/mswea/tests/test_mswea_factory_receipt_router_v1.py; then
  policy="PASS"
  exit_code=0
fi

echo "POLICY_FACTORY_076_IMPL_001=${policy}"
echo "exit=${exit_code}"
exit "${exit_code}"
