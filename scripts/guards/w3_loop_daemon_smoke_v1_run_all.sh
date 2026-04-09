#!/usr/bin/env bash
# W3 loop daemon smoke guard.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
DAEMON="${ROOT}/scripts/tools/w3_loop_daemon_v1.sh"

fail() {
  echo "RESULT=FAIL reason=$1" >&2
  exit 1
}

if [[ -n "$(git -C "${ROOT}" status --porcelain)" ]]; then
  fail "repo_dirty_before"
fi

out="$(MODE=auto CONFIRM_EXECUTION=no bash "${DAEMON}")"
echo "${out}"

if ! echo "${out}" | rg -q "PULL_TASKS_FOUND="; then
  fail "missing_pull_tasks_found"
fi
if ! echo "${out}" | rg -q "L2B_CREATED="; then
  fail "missing_l2b_created"
fi
if ! echo "${out}" | rg -q "RESULT=PASS"; then
  fail "missing_result_pass"
fi

if [[ -n "$(git -C "${ROOT}" status --porcelain)" ]]; then
  fail "repo_dirty_after"
fi

echo "RESULT=PASS"
