#!/usr/bin/env bash
set -euo pipefail

source scripts/guards/_lib/mswea_guard_preamble_v1.sh

echo "TASK_ID=MSWEA-ROADMAP-R8-004"

policy="FAIL"
exit_code=1

python3 -m pytest -q -o addopts= tools/mswea/tests/test_snapshot_builder_v1.py tools/mswea/tests/test_mswea_status_v1.py
policy="PASS"
exit_code=0

echo "POLICY_MSWEA_ROADMAP_R8_004=${policy}"
echo "exit=${exit_code}"
exit "$exit_code"
