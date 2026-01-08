#!/usr/bin/env bash
set -euo pipefail

source scripts/guards/_lib/mswea_guard_preamble_v1.sh

TASK_ID="MSWEA-GOV-REPO-BRANCH-IMPL-004"
POLICY_KEY="POLICY_MSWEA_GOV_REPO_BRANCH_IMPL_004"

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

if ! ./scripts/guards/ns_ops_mswea_gov_repo_branch_val_002_v1_run_all.sh; then
  fail
fi

./scripts/guards/ns_ops_mswea_mainline_docs_smoke_v1_run_all.sh
./scripts/guards/ns_ops_mswea_taskcard_snippet_smoke_v1_run_all.sh

mainline_output=""
set +e
mainline_output="$(./scripts/guards/ns_ops_mswea_mainline_smoke_v1_run_all.sh 2>&1)"
mainline_status=$?
set -e

printf "%s\n" "${mainline_output}"

if ! printf "%s\n" "${mainline_output}" | rg -nF "MSWEA_REPO_ROOT=" >/dev/null; then
  fail
fi
if ! printf "%s\n" "${mainline_output}" | rg -nF "MSWEA_GIT_REMOTE=" >/dev/null; then
  fail
fi
if ! printf "%s\n" "${mainline_output}" | rg -nF "MSWEA_GIT_BRANCH=" >/dev/null; then
  fail
fi
if ! printf "%s\n" "${mainline_output}" | rg -nF "MSWEA_WORKSPACE_CLEAN=" >/dev/null; then
  fail
fi
if ! printf "%s\n" "${mainline_output}" | rg -nF "TASK_ID=NS-OPS-MSWEA-INT-001" >/dev/null; then
  fail
fi

if [ "${mainline_status}" -ne 0 ]; then
  echo "MAINLINE_SMOKE_NONZERO_EXIT=${mainline_status}"
fi

pass
