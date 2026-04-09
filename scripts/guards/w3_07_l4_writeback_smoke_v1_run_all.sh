#!/usr/bin/env bash
# W3-07 L4 writeback automator smoke guard.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
AUTOMATOR="${ROOT}/scripts/tools/w3_l4_writeback_automator_v1.sh"

fail() {
  echo "RESULT=FAIL reason=$1" >&2
  exit 1
}

if [[ -n "$(git -C "${ROOT}" status --porcelain)" ]]; then
  fail "repo_dirty_before"
fi

out="$("${AUTOMATOR}")"
echo "${out}"

if ! echo "${out}" | rg -q "^PAYLOADS_DISCOVERED="; then
  fail "missing_payloads_discovered"
fi
if ! echo "${out}" | rg -q "^WRITEBACKS_ATTEMPTED="; then
  fail "missing_writebacks_attempted"
fi
if ! echo "${out}" | rg -q "^WRITEBACKS_OK="; then
  fail "missing_writebacks_ok"
fi
if ! echo "${out}" | rg -q "^RESULT=PASS"; then
  fail "missing_result_pass"
fi

if [[ -n "$(git -C "${ROOT}" status --porcelain)" ]]; then
  fail "repo_dirty_after"
fi

echo "RESULT=PASS"
