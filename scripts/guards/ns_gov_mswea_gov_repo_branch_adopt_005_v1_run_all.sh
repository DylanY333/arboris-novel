#!/usr/bin/env bash
set -euo pipefail

source scripts/guards/_lib/mswea_guard_preamble_v1.sh

TASK_ID="MSWEA-GOV-REPO-BRANCH-IMPL-005"
POLICY_KEY="POLICY_MSWEA_GOV_REPO_BRANCH_IMPL_005"

pass() {
  echo "${POLICY_KEY}=PASS"
  echo "exit=0"
  exit 0
}

fail() {
  echo "${POLICY_KEY}=FAIL"
  echo "exit=1"
  exit 1
}

echo "TASK_ID=${TASK_ID}"

if ! ./scripts/guards/ns_gov_mswea_gov_repo_branch_val_003_v1_run_all.sh; then
  fail
fi

./scripts/guards/ns_gov_gx_preflight_v1_run_all.sh
./scripts/guards/ns_gov_evidence_reply_pack_v1_run_all.sh

pass
