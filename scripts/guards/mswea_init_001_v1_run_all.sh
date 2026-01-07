#!/usr/bin/env bash
set -euo pipefail
source scripts/guards/_lib/mswea_guard_preamble_v1.sh

ROOT="$(git rev-parse --show-toplevel)"
TASK_ID="MSWEA-INIT-001"
POLICY="PASS"

cd "${ROOT}"

echo "TASK_ID=${TASK_ID}"

if [ -d "${ROOT}/runner" ]; then
  POLICY="FAIL"
fi
if [ -d "${ROOT}/guards" ]; then
  POLICY="FAIL"
fi
if [ -f "${ROOT}/main" ]; then
  POLICY="FAIL"
fi

if ! python3 -m pytest -q -o addopts= tools/mswea/tests/test_mswea_init_v1.py; then
  POLICY="FAIL"
fi

if ! ./scripts/guards/mswea_workspace_roots_guard_v1_run_all.sh; then
  POLICY="FAIL"
fi
if ! ./scripts/guards/mswea_legacy_boundary_guard_v1_run_all.sh; then
  POLICY="FAIL"
fi

echo "POLICY_MSWEA_INIT_001=${POLICY}"
if [ "${POLICY}" != "PASS" ]; then
  echo "exit=1"
  exit 1
fi

echo "exit=0"
