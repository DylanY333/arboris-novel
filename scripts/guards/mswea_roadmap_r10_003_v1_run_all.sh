#!/usr/bin/env bash
set -euo pipefail

source scripts/guards/_lib/mswea_guard_preamble_v1.sh

echo "TASK_ID=MSWEA-ROADMAP-R10-003"

policy="FAIL"
exit_code=1

python3 -m pytest -q -o addopts= tools/mswea/tests/test_dispatch_plan_builder_v1.py
policy="PASS"
exit_code=0

echo "POLICY_MSWEA_ROADMAP_R10_003=${policy}"
echo "exit=${exit_code}"
exit "$exit_code"
