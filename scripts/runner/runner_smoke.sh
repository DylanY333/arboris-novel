#!/usr/bin/env bash
set -euo pipefail
echo "RUNNER_SMOKE_START"
echo "JOB_ID=${1:-smoke}"
echo "TASK_ID=${2:-TASK}"
echo "SYSTEM_ROLE=${SYSTEM_ROLE:-UNKNOWN}"
echo "STATUS=PASS"
echo "RUNNER_SMOKE_END"
