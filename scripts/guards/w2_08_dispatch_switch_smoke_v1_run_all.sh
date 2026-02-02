#!/usr/bin/env bash
# W2-08 dispatch switch smoke test.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
SWITCH="${ROOT}/scripts/tools/wave2_dispatch_switch_v1.py"
SSOT="${ROOT}/docs/mswea/contracts/wave2_codex_cli_dispatch_policy_ssot_v1.md"
SSOT_SNAPSHOT="$(mktemp)"

fail() {
  echo "RESULT=FAIL reason=$1"
  exit 1
}

cleanup() {
  if [[ -f "${SSOT_SNAPSHOT}" ]]; then
    cat "${SSOT_SNAPSHOT}" > "${SSOT}"
    rm -f "${SSOT_SNAPSHOT}"
  fi
}

trap cleanup EXIT

check_clean() {
  local status
  status="$(git -C "${ROOT}" status --porcelain)"
  if [[ -n "${status}" ]]; then
    echo "GIT_STATUS_CLEAN=false"
    return 1
  fi
  echo "GIT_STATUS_CLEAN=true"
  return 0
}

check_clean || fail "dirty_repo_before_run"
cp "${SSOT}" "${SSOT_SNAPSHOT}"

status_out="$(python3 "${SWITCH}" --status)"

on_out="$(python3 "${SWITCH}" --on)"
status_on="$(python3 "${SWITCH}" --status)"

off_out="$(python3 "${SWITCH}" --off)"
status_off="$(python3 "${SWITCH}" --status)"

if ! echo "${status_out}" | rg -q "KILLSWITCH=(ON|OFF)"; then
  fail "missing_status"
fi
if ! echo "${status_on}" | rg -q "KILLSWITCH=ON"; then
  fail "on_failed"
fi
if ! echo "${status_off}" | rg -q "KILLSWITCH=OFF"; then
  fail "off_failed"
fi
if ! echo "${status_off}" | rg -q "ROLLBACK=(ON|OFF)"; then
  fail "missing_rollback"
fi

cleanup
check_clean || fail "dirty_repo_after_run"

echo "${status_out}"
echo "${status_on}"
echo "${status_off}"
echo "RESULT=PASS"
