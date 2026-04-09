#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
TOOL="${ROOT}/scripts/tools/w3_codex_context_matrix_v1.sh"
FAIL_ROOT="${ROOT}/artifacts/codex_env_matrix/failures"
LATEST_JSON="${ROOT}/artifacts/codex_env_matrix/latest.json"
LATEST_SUMMARY="${ROOT}/artifacts/codex_env_matrix/latest.summary.txt"

W3_MATRIX_GLOBAL_TIMEOUT_SEC="${W3_MATRIX_GLOBAL_TIMEOUT_SEC:-45}"

mkdir -p "${FAIL_ROOT}"

run_with_timeout() {
  local sec="$1"
  shift
  perl -e '$SIG{ALRM}=sub{exit 124}; alarm shift; exec @ARGV;' "$sec" "$@"
}

write_receipt() {
  local reason="$1"
  local failed_contexts_json="$2"
  local reasons_by_context_json="$3"
  local codex_bin_value="$4"
  local codex_home_value="$5"

  local ts
  ts="$(date -u +%Y%m%dT%H%M%SZ)"
  local receipt="${FAIL_ROOT}/${ts}.json"

  python3 - <<'PY' "${receipt}" "${reason}" "${failed_contexts_json}" "${reasons_by_context_json}" "${codex_bin_value}" "${codex_home_value}" "${LATEST_JSON}" "${LATEST_SUMMARY}"
import json
import sys
from datetime import datetime, timezone

receipt = sys.argv[1]
reason = sys.argv[2]
failed_contexts = json.loads(sys.argv[3])
reasons_by_context = json.loads(sys.argv[4])
codex_bin = sys.argv[5]
codex_home = sys.argv[6]
latest_json_path = sys.argv[7]
summary_path = sys.argv[8]

payload = {
    "schema": "w3_codex_context_matrix_failure_receipt_v1",
    "ts_utc": datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ"),
    "failed_contexts": failed_contexts,
    "reasons_by_context": reasons_by_context,
    "policy": {
        "decision": "ABORT",
        "human_required": True,
        "retry": False,
        "reason": reason,
    },
    "CODEX_BIN": codex_bin,
    "CODEX_HOME": codex_home,
    "latest_json_path": latest_json_path,
    "summary_path": summary_path,
}
with open(receipt, "w", encoding="utf-8") as f:
    json.dump(payload, f, indent=2, sort_keys=True)
    f.write("\n")
PY

  echo "FAIL_RECEIPT_PATH=${receipt}"
}

if [[ ! -x "${TOOL}" ]]; then
  write_receipt "tool_missing_or_not_executable" "[]" "{}" "${CODEX_BIN:-}" "${CODEX_HOME:-}"
  echo "RESULT=FAIL reason=codex_context_matrix_failed"
  exit 1
fi

out=""
tool_rc=0
out="$(run_with_timeout "${W3_MATRIX_GLOBAL_TIMEOUT_SEC}" "${TOOL}" 2>&1)" || tool_rc=$?
echo "${out}"

if [[ "${tool_rc}" -eq 124 ]]; then
  write_receipt "matrix_global_timeout" "[]" "{}" "${CODEX_BIN:-}" "${CODEX_HOME:-}"
  echo "RESULT=FAIL reason=codex_context_matrix_failed"
  exit 1
fi

if [[ ! -s "${LATEST_JSON}" || ! -s "${LATEST_SUMMARY}" ]]; then
  write_receipt "matrix_outputs_missing" "[]" "{}" "${CODEX_BIN:-}" "${CODEX_HOME:-}"
  echo "RESULT=FAIL reason=codex_context_matrix_failed"
  exit 1
fi

parsed="$(python3 - <<'PY' "${LATEST_JSON}"
import json
import sys

path = sys.argv[1]
with open(path, encoding='utf-8') as f:
    d = json.load(f)

failed = d.get('failed_contexts', [])
reasons = d.get('reasons_by_context', {})
result = d.get('result', 'FAIL')
codex_bin = d.get('codex_bin', '')
codex_home = d.get('codex_home', '')
has_bad = result != 'PASS'
if not has_bad:
    for row in d.get('contexts', []):
        for key in ('net_dns', 'net_https', 'auth', 'codex_exec'):
            if key in row and row[key].get('status') in ('FAIL', 'TIMEOUT'):
                has_bad = True
                failed.append(row.get('context_id', 'unknown'))
                reasons.setdefault(row.get('context_id', 'unknown'), row[key].get('reason', 'unknown'))
                break

print('1' if has_bad else '0')
print(json.dumps(failed))
print(json.dumps(reasons))
first_reason = 'codex_context_matrix_failed'
if reasons:
    first_reason = next(iter(reasons.values()))
print(first_reason)
print(codex_bin)
print(codex_home)
PY
)"

has_bad="$(echo "${parsed}" | sed -n '1p')"
failed_contexts_json="$(echo "${parsed}" | sed -n '2p')"
reasons_by_context_json="$(echo "${parsed}" | sed -n '3p')"
first_reason="$(echo "${parsed}" | sed -n '4p')"
matrix_codex_bin="$(echo "${parsed}" | sed -n '5p')"
matrix_codex_home="$(echo "${parsed}" | sed -n '6p')"
receipt_codex_bin="${CODEX_BIN:-${matrix_codex_bin}}"
receipt_codex_home="${CODEX_HOME:-${matrix_codex_home}}"

if [[ "${has_bad}" == "1" || "${tool_rc}" -ne 0 ]]; then
  if [[ "${first_reason}" == "" ]]; then
    first_reason="codex_context_matrix_failed"
  fi
  write_receipt "${first_reason}" "${failed_contexts_json}" "${reasons_by_context_json}" "${receipt_codex_bin}" "${receipt_codex_home}"
  echo "RESULT=FAIL reason=codex_context_matrix_failed"
  exit 1
fi

echo "RESULT=PASS"
