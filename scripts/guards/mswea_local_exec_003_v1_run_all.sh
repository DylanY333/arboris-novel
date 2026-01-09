#!/usr/bin/env bash
set -euo pipefail

source scripts/guards/_lib/mswea_guard_preamble_v1.sh

echo "TASK_ID=MSWEA-LOCAL-EXEC-003"

policy="FAIL"
exit_code=1

DOC_PATH="docs/mswea/ops/local_exec_runbook_v1.md"

rg -n "MSWEA_LOCAL_EXEC_APPLY" "${DOC_PATH}" >/dev/null
rg -n "DRY-RUN" "${DOC_PATH}" >/dev/null
rg -n "BLOCKED_BY_GIT_WRITE" "${DOC_PATH}" >/dev/null
rg -n "mswea_git_write_fix_pack_v1" "${DOC_PATH}" >/dev/null
rg -n "launchctl" "${DOC_PATH}" >/dev/null

policy="PASS"
exit_code=0

echo "POLICY_MSWEA_LOCAL_EXEC_003=${policy}"
echo "exit=${exit_code}"
exit "$exit_code"
