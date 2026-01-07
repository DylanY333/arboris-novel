#!/usr/bin/env bash
set -euo pipefail
source scripts/guards/_lib/mswea_guard_preamble_v1.sh

ROOT="$(git rev-parse --show-toplevel)"
TASK_ID="MSWEA-SPLIT-EXEC-001"
POLICY="PASS"
TMP_BRANCH=""

cd "${ROOT}"

echo "TASK_ID=${TASK_ID}"

if [ -d "${ROOT}/runner" ]; then
  POLICY="FAIL"
fi
if [ -d "${ROOT}/guards" ]; then
  POLICY="FAIL"
fi
if [ -f "${ROOT}/main" ]; then
  POLICY="FAIL"
fi

if [ "$(git status --porcelain | wc -l | tr -d ' ')" != "0" ]; then
  POLICY="FAIL"
fi

lock_path="${ROOT}/.git/index.lock"
if ! (touch "${lock_path}" && rm -f "${lock_path}"); then
  POLICY="FAIL"
fi

cleanup_branch() {
  if [ -n "${TMP_BRANCH}" ]; then
    git branch -D "${TMP_BRANCH}" >/dev/null 2>&1 || true
  fi
}
trap cleanup_branch EXIT

if [ "${POLICY}" = "PASS" ]; then
  stamp=$(date +%Y%m%d%H%M%S)
  TMP_BRANCH="mswea_dist_split_tmp_${stamp}_$$"
  if ! git subtree split --prefix=tools/mswea_dist -b "${TMP_BRANCH}" >/dev/null 2>&1; then
    POLICY="FAIL"
  fi

  if ! git show "${TMP_BRANCH}:VERSION" >/dev/null 2>&1; then
    POLICY="FAIL"
  fi
  if ! git show "${TMP_BRANCH}:README.md" >/dev/null 2>&1; then
    POLICY="FAIL"
  fi
fi

echo "POLICY_MSWEA_SPLIT_EXEC_001=${POLICY}"
if [ "${POLICY}" != "PASS" ]; then
  echo "exit=1"
  exit 1
fi

echo "exit=0"
