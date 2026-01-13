#!/usr/bin/env bash
set -euo pipefail

if [ -f scripts/guards/_lib/mswea_guard_preamble_v1.sh ]; then
  # shellcheck disable=SC1091
  source scripts/guards/_lib/mswea_guard_preamble_v1.sh
fi

TASK_ID="FACTORY-088-IMPL-001"
POLICY_ID="POLICY_FACTORY_088_IMPL_001"
status="PASS"

echo "TASK_ID=$TASK_ID"

if ! bash scripts/guards/mswea_factory_086_impl_001_v1_run_all.sh; then
  status="FAIL"
fi

if ! bash scripts/guards/mswea_factory_087_impl_001_v1_run_all.sh; then
  status="FAIL"
fi

if [ "$status" = "PASS" ]; then
  echo "$POLICY_ID=PASS"
  echo "exit=0"
  exit 0
fi

echo "$POLICY_ID=FAIL"
echo "exit=1"
exit 1
