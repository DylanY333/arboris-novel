#!/usr/bin/env bash
set -euo pipefail

ROOT="$(git rev-parse --show-toplevel)"
EXECUTOR="${ROOT}/scripts/tools/codex_cli/l2_patch_only_executor_v1.sh"

fail() {
  echo "RESULT=FAIL reason=$1"
  exit 1
}

if [[ -n "$(git status --porcelain)" ]]; then
  fail "repo_dirty_before"
fi

set +e
run_out="$(L2_TASK_ID=W2-01 bash "${EXECUTOR}" 2>&1)"
run_code=$?
set -e

EVIDENCE_DIR="$(echo "${run_out}" | rg "^EVIDENCE_DIR=" | tail -n1 | cut -d= -f2-)"
PATCH_PATH="$(echo "${run_out}" | rg "^PATCH_PATH=" | tail -n1 | cut -d= -f2-)"
RESULT_LINE="$(echo "${run_out}" | rg "^RESULT=" | tail -n1)"

if [[ -z "${EVIDENCE_DIR}" || -z "${PATCH_PATH}" || -z "${RESULT_LINE}" ]]; then
  echo "${run_out}"
  fail "missing_executor_output"
fi

kill_out="$(python3 scripts/tools/wave2_dispatch_switch_v1.py --status)"
if ! echo "${kill_out}" | rg -q "KILLSWITCH=ON"; then
  echo "${kill_out}"
  fail "killswitch_not_on"
fi

if [[ -n "$(git status --porcelain)" ]]; then
  fail "repo_dirty_after"
fi

if [[ ! -f "${PATCH_PATH}" ]]; then
  fail "patch_missing"
fi

if [[ -s "${PATCH_PATH}" ]]; then
  if echo "${RESULT_LINE}" | rg -q "RESULT=FAIL"; then
    fail "patch_nonempty_but_fail"
  fi
else
  if [[ "${RESULT_LINE}" != "RESULT=FAIL reason=empty_patch" ]]; then
    fail "empty_patch_without_reason"
  fi
fi

if [[ ${run_code} -ne 0 ]]; then
  if [[ "${RESULT_LINE}" != "RESULT=FAIL reason=empty_patch" ]]; then
    fail "executor_failed"
  fi
fi

echo "EVIDENCE_DIR=${EVIDENCE_DIR}"
echo "PATCH_PATH=${PATCH_PATH}"
echo "RESULT=PASS"
