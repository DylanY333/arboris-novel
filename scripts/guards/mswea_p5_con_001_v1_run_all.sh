#!/usr/bin/env bash
set -euo pipefail

TASK_ID="MSWEA-P5-CON-001"
DOC_PATH="docs/mswea/contracts/policy_promotion_rules_v1.md"

pass() {
  echo "POLICY_MSWEA_P5_CON_001=PASS"
  echo "exit=0"
  exit 0
}

fail() {
  echo "POLICY_MSWEA_P5_CON_001=FAIL"
  echo "exit=1"
  exit 1
}

echo "TASK_ID=${TASK_ID}"

test -f "${DOC_PATH}" || fail

rg -n "proposal -> approve -> enact" "${DOC_PATH}" >/dev/null || fail
rg -n "requires_human_approval: true" "${DOC_PATH}" >/dev/null || fail
rg -n "No automatic enactment" "${DOC_PATH}" >/dev/null || fail
rg -n "audit trail" "${DOC_PATH}" >/dev/null || fail
rg -n "only modify docs/mswea/\\*\\*" "${DOC_PATH}" >/dev/null || fail
rg -n "BLOCKED_BY_ASSUMPTION_BREAK" "${DOC_PATH}" >/dev/null || fail
rg -n "proposal_id" "${DOC_PATH}" >/dev/null || fail
rg -n "approval_status" "${DOC_PATH}" >/dev/null || fail

pass
