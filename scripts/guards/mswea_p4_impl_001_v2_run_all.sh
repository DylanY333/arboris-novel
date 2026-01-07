#!/usr/bin/env bash
set -euo pipefail
source scripts/guards/_lib/mswea_guard_preamble_v1.sh

ROOT="$(git rev-parse --show-toplevel)"
TASK_ID="MSWEA-P4-IMPL-001v2"
POLICY="PASS"

cd "${ROOT}"

echo "TASK_ID=${TASK_ID}"

if ! python3 -m pytest -q -o addopts= tools/mswea/tests/test_mswea_guard_manifest_validate_v1.py; then
  POLICY="FAIL"
fi

if ! python3 scripts/tools/mswea_guard_manifest_validate_v1.py; then
  POLICY="FAIL"
fi

echo "POLICY_MSWEA_P4_IMPL_001V2=${POLICY}"
if [ "${POLICY}" != "PASS" ]; then
  echo "exit=1"
  exit 1
fi

echo "exit=0"
