#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
ENV_HELPER="${ROOT}/scripts/tools/ns_codex_runtime_env_v1.sh"
NETCHECK="${ROOT}/scripts/tools/w3_codex_netcheck_v1.sh"
POLICY_TOOL="${ROOT}/scripts/tools/w3_codex_failure_policy_v1.py"
FAIL_ROOT="${ROOT}/artifacts/codex_env/failures"
mkdir -p "${FAIL_ROOT}"

if [[ -f "${ENV_HELPER}" ]]; then
  # shellcheck disable=SC1090
  if ! source "${ENV_HELPER}" >/tmp/w3_codex_runtime_env.out 2>&1; then
    env_out="$(cat /tmp/w3_codex_runtime_env.out 2>/dev/null || true)"
    echo "CODEX_BIN_OK=false"
    echo "CODEX_HOME_OK=false"
    echo "CODEX_AUTH_OK=false"
    echo "NETCHECK_OK=false"
    echo "RESULT=FAIL reason=$(echo "${env_out}" | grep -E '^RESULT=FAIL reason=' | tail -n1 | sed -E 's/^RESULT=FAIL reason=//')"
    exit 1
  fi
fi

CODEX_BIN_OK="false"
CODEX_HOME_OK="false"
CODEX_AUTH_OK="false"
NETCHECK_OK="false"
FAIL_REASON="unknown"
CODEX_AUTH_SOURCE="none"
receipt_reason=""

write_fail_receipt() {
  local reason="$1"
  local ts decision human_required retry policy_reason receipt
  ts="$(date -u +%Y%m%dT%H%M%SZ)"
  receipt="${FAIL_ROOT}/${ts}.json"
  policy_out="$(printf '%s\n' '{"failure_class":"unknown","confidence":"low"}' | python3 "${POLICY_TOOL}" || true)"
  decision="$(echo "${policy_out}" | grep -E '^DECISION=' | tail -n1 | cut -d= -f2- || echo ABORT)"
  human_required="$(echo "${policy_out}" | grep -E '^HUMAN_REQUIRED=' | tail -n1 | cut -d= -f2- || echo true)"
  retry="$(echo "${policy_out}" | grep -E '^RETRY=' | tail -n1 | cut -d= -f2- || echo false)"
  policy_reason="$(echo "${policy_out}" | grep -E '^REASON=' | tail -n1 | cut -d= -f2- || echo failure_class_unknown_low_confidence)"
  python3 - <<'PY' "${receipt}" "${reason}" "${decision}" "${human_required}" "${retry}" "${policy_reason}" "${CODEX_BIN:-}" "${CODEX_HOME:-}" "${CODEX_AUTH_SOURCE}" "${NETCHECK_OK}" "${FAIL_REASON}"
import json
import sys
from datetime import datetime, timezone

(
    out_path,
    reason,
    decision,
    human_required,
    retry,
    policy_reason,
    codex_bin,
    codex_home,
    auth_source,
    netcheck_ok,
    netcheck_reason,
) = sys.argv[1:12]
payload = {
    "schema": "w3_codex_runtime_guard_failure_receipt_v1",
    "ts_utc": datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ"),
    "reason": reason,
    "codex_bin": codex_bin,
    "codex_home": codex_home,
    "auth_source": auth_source,
    "netcheck_ok": netcheck_ok == "true",
    "netcheck_reason": netcheck_reason,
    "policy": {
        "decision": decision,
        "human_required": human_required,
        "retry": retry,
        "reason": policy_reason,
    },
}
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(payload, f, indent=2, sort_keys=True)
    f.write("\n")
PY
  echo "FAIL_RECEIPT_PATH=${receipt}"
}

if [[ -x "${CODEX_BIN:-}" ]]; then
  if "${CODEX_BIN}" --version >/tmp/w3_codex_runtime_version.out 2>/dev/null; then
    CODEX_BIN_OK="true"
  fi
fi

if mkdir -p "${CODEX_HOME}" 2>/dev/null; then
  if touch "${CODEX_HOME}/.w3_write_test" 2>/dev/null; then
    rm -f "${CODEX_HOME}/.w3_write_test"
    CODEX_HOME_OK="true"
  fi
fi

if [[ -n "${CODEX_API_KEY:-}" ]]; then
  CODEX_AUTH_OK="true"
  CODEX_AUTH_SOURCE="api_key"
elif [[ -s "${CODEX_HOME}/auth.json" ]]; then
  CODEX_AUTH_OK="true"
  CODEX_AUTH_SOURCE="auth_json"
fi

net_out="$("${NETCHECK}" 2>&1 || true)"
echo "${net_out}" > /tmp/w3_codex_netcheck.out
if echo "${net_out}" | grep -q "^RESULT=PASS"; then
  NETCHECK_OK="true"
else
  FAIL_REASON="$(echo "${net_out}" | grep -E -m1 '^RESULT=FAIL reason=' | sed -E 's/^RESULT=FAIL reason=//' || true)"
fi

echo "CODEX_BIN_OK=${CODEX_BIN_OK}"
echo "CODEX_HOME_OK=${CODEX_HOME_OK}"
echo "CODEX_AUTH_OK=${CODEX_AUTH_OK}"
echo "CODEX_AUTH_SOURCE=${CODEX_AUTH_SOURCE}"
echo "NETCHECK_OK=${NETCHECK_OK}"

if [[ "${CODEX_BIN_OK}" != "true" ]]; then
  write_fail_receipt "codex_bin_not_ready"
  echo "RESULT=FAIL reason=codex_bin_not_ready"
  exit 1
fi
if [[ "${CODEX_HOME_OK}" != "true" ]]; then
  write_fail_receipt "codex_home_not_writable"
  echo "RESULT=FAIL reason=codex_home_not_writable"
  exit 1
fi
if [[ "${CODEX_AUTH_OK}" != "true" ]]; then
  write_fail_receipt "auth_missing"
  echo "RESULT=FAIL reason=auth_missing"
  exit 1
fi
if [[ "${NETCHECK_OK}" != "true" ]]; then
  write_fail_receipt "${FAIL_REASON:-netcheck_failed}"
  echo "RESULT=FAIL reason=${FAIL_REASON:-netcheck_failed}"
  exit 1
fi

echo "RESULT=PASS"
