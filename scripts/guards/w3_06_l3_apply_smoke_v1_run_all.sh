#!/usr/bin/env bash
# W3-06 L3 apply automator smoke guard.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
AUTOMATOR="${ROOT}/scripts/tools/w3_l3_apply_automator_v1.sh"

fail() {
  echo "RESULT=FAIL reason=$1" >&2
  exit 1
}

if [[ -n "$(git -C "${ROOT}" status --porcelain)" ]]; then
  fail "repo_dirty_before"
fi

out="$("${AUTOMATOR}")"
echo "${out}"

if ! echo "${out}" | rg -q "^TASKS_DISCOVERED="; then
  fail "missing_tasks_discovered"
fi
if ! echo "${out}" | rg -q "^TASKS_APPLIED="; then
  fail "missing_tasks_applied"
fi
if ! echo "${out}" | rg -q "^COMMITS_CREATED="; then
  fail "missing_commits_created"
fi
if ! echo "${out}" | rg -q "^PAYLOADS_WRITTEN="; then
  fail "missing_payloads_written"
fi
if ! echo "${out}" | rg -q "^RESULT=PASS"; then
  fail "missing_result_pass"
fi

if [[ -n "$(git -C "${ROOT}" status --porcelain)" ]]; then
  fail "repo_dirty_after"
fi

echo "RESULT=PASS"
