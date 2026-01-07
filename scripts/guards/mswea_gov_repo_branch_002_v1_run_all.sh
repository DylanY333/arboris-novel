#!/usr/bin/env bash
set -euo pipefail
source scripts/guards/_lib/mswea_guard_preamble_v1.sh

TASK_ID="MSWEA-GOV-REPO-BRANCH-IMPL-002"
POLICY_KEY="POLICY_MSWEA_GOV_REPO_BRANCH_IMPL_002"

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

KEY_LINES=(
  "MSWEA_REPO_ROOT="
  "MSWEA_GIT_REMOTE="
  "MSWEA_GIT_BRANCH="
  "MSWEA_WORKSPACE_CLEAN="
)

run_guard() {
  local guard_path="$1"
  local output=""
  local status=0

  set +e
  output="$("${guard_path}" 2>&1)"
  status=$?
  set -e

  printf "%s\n" "${output}"

  if [ "${status}" -ne 0 ]; then
    return 1
  fi

  for key in "${KEY_LINES[@]}"; do
    if ! printf "%s\n" "${output}" | rg -nF "${key}" >/dev/null; then
      return 1
    fi
  done

  return 0
}

run_guard "./scripts/guards/mswea_workspace_roots_guard_v1_run_all.sh" || fail
run_guard "./scripts/guards/mswea_legacy_boundary_guard_v1_run_all.sh" || fail

pass
