#!/usr/bin/env bash
set -euo pipefail

source scripts/guards/_lib/mswea_guard_preamble_v1.sh

echo "TASK_ID=MSWEA-LOCAL-EXEC-004"

policy="FAIL"
exit_code=1

python3 -m pytest -q -o addopts= tools/mswea/tests/test_mswea_local_exec_enqueue_v1.py
policy="PASS"
exit_code=0

echo "POLICY_MSWEA_LOCAL_EXEC_004=${policy}"
echo "exit=${exit_code}"
exit "$exit_code"
