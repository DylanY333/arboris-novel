#!/usr/bin/env bash
set -euo pipefail

source scripts/guards/_lib/mswea_guard_preamble_v1.sh

TASK_ID="MSWEA-GOV-REPO-BRANCH-IMPL-003"
POLICY_KEY="POLICY_MSWEA_GOV_REPO_BRANCH_IMPL_003"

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

if ! ./scripts/guards/mswea_gov_repo_branch_val_001_v1_run_all.sh; then
  fail
fi

./scripts/guards/mswea_workspace_roots_guard_v1_run_all.sh
./scripts/guards/mswea_legacy_boundary_guard_v1_run_all.sh
./scripts/guards/mswea_p4_impl_001_v2_run_all.sh

pass
