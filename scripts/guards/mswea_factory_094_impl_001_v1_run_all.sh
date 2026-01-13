#!/usr/bin/env bash
set -euo pipefail

if [ -f scripts/guards/_lib/mswea_guard_preamble_v1.sh ]; then
  # shellcheck disable=SC1091
  source scripts/guards/_lib/mswea_guard_preamble_v1.sh
fi

TASK_ID="FACTORY-094-IMPL-001"
POLICY_ID="POLICY_FACTORY_094_IMPL_001"

echo "TASK_ID=$TASK_ID"

if python3 -m pytest -q -o addopts= tools/mswea/tests/test_mswea_factory_seal_request_from_codex_result_v1.py; then
  echo "$POLICY_ID=PASS"
  echo "exit=0"
  exit 0
fi

echo "$POLICY_ID=FAIL"
echo "exit=1"
exit 1
