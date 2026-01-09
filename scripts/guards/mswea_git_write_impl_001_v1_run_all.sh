#!/usr/bin/env bash
set -euo pipefail

source scripts/guards/_lib/mswea_guard_preamble_v1.sh

echo "TASK_ID=MSWEA-GIT-WRITE-IMPL-001"

policy="FAIL"
exit_code=1

python3 -m pytest -q -o addopts= tools/mswea/tests/test_preflight_git_write_health_v1.py
policy="PASS"
exit_code=0

echo "POLICY_MSWEA_GIT_WRITE_IMPL_001=${policy}"
echo "exit=${exit_code}"
exit "$exit_code"
