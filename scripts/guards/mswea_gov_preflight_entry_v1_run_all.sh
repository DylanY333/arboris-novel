#!/usr/bin/env bash
set -euo pipefail

source scripts/guards/_lib/mswea_guard_preamble_v1.sh

TASK_ID="MSWEA-GOV-PREFLIGHT-ENTRY-001"
POLICY_KEY="POLICY_MSWEA_GOV_PREFLIGHT_ENTRY_001"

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

guard_primary="./scripts/guards/ns_gov_mswea_gov_repo_branch_adopt_005_v1_run_all.sh"
guard_fallback="./scripts/guards/mswea_gov_repo_branch_adopt_003_v1_run_all.sh"

if [ -f "${guard_primary}" ]; then
  echo "GOV_PREFLIGHT_GUARD=${guard_primary}"
  "${guard_primary}"
  pass
fi

if [ -f "${guard_fallback}" ]; then
  echo "GOV_PREFLIGHT_GUARD=${guard_fallback}"
  "${guard_fallback}"
  pass
fi

fail
