#!/usr/bin/env bash
set -euo pipefail

source scripts/guards/_lib/mswea_guard_preamble_v1.sh

echo "TASK_ID=MSWEA-ROADMAP-R7-003"

policy="FAIL"
exit_code=1

python3 -m pytest -q -o addopts= tools/mswea/tests/test_closeout_hook_advance_task_v1.py
policy="PASS"
exit_code=0

echo "POLICY_MSWEA_ROADMAP_R7_003=${policy}"
echo "exit=${exit_code}"
exit "$exit_code"
