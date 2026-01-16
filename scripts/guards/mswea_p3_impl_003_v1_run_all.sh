#!/usr/bin/env bash
set -euo pipefail

TASK_ID="MSWEA-P3-IMPL-003"

echo "TASK_ID=${TASK_ID}"

python3 -m pytest -q -o addopts= tools/mswea/tests/test_mswea_evidence_capture_v2.py

POLICY_MSWEA_P3_IMPL_003=PASS

echo "POLICY_MSWEA_P3_IMPL_003=${POLICY_MSWEA_P3_IMPL_003}"
echo "exit=0"
