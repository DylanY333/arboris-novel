#!/usr/bin/env bash
set -euo pipefail

source scripts/guards/_lib/mswea_guard_preamble_v1.sh

echo "TASK_ID=MSWEA-LOCAL-EXEC-001"

policy="FAIL"
exit_code=1

DOC_PATH="docs/mswea/contracts/local_exec_contract_ssot_v1.md"

rg -n "^## Inbox Layout" "${DOC_PATH}" >/dev/null
rg -n "^## Manifest Schema" "${DOC_PATH}" >/dev/null
rg -n "^## Locking" "${DOC_PATH}" >/dev/null
rg -n "^## Execution Steps" "${DOC_PATH}" >/dev/null
rg -n "^## Audit Schema" "${DOC_PATH}" >/dev/null
rg -n "^## Failure Semantics" "${DOC_PATH}" >/dev/null

policy="PASS"
exit_code=0

echo "POLICY_MSWEA_LOCAL_EXEC_001=${policy}"
echo "exit=${exit_code}"
exit "$exit_code"
