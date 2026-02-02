#!/usr/bin/env bash
# Wave2-04 Codex CLI dry-run adapter smoke test.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
ADAPTER="${ROOT}/scripts/tools/codex_cli/codex_cli_exec_adapter_dryrun_v1.py"
JOB_PATH="${ROOT}/data/codex_jobs/W2-01.job.json"
TS="$(date -u +%Y%m%d_%H%M%S)"
OUT_DIR="${ROOT}/artifacts/codex_dryrun/W2-01/${TS}"

fail() {
  echo "EVIDENCE_DIR=${OUT_DIR}"
  echo "RESULT=FAIL reason=$1"
  exit 1
}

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

# Pre-flight: repository must be clean before running.
check_clean || fail "dirty_repo_before_run"

adapter_log="$(mktemp)"
set +e
python3 "${ADAPTER}" --job-path "${JOB_PATH}" --out-dir "${OUT_DIR}" >"${adapter_log}" 2>&1
adapter_rc=$?
set -e

cat "${adapter_log}"
rm -f "${adapter_log}"

if [[ ! -d "${OUT_DIR}" ]]; then
  fail "missing_evidence_dir"
fi

required=("exec.stdout.txt" "exec.stderr.txt" "exec.exitcode.txt" "job.json" "result.json")
for f in "${required[@]}"; do
  if [[ ! -f "${OUT_DIR}/${f}" ]]; then
    fail "missing_evidence_${f}"
  fi
done

read_status_reason() {
  python3 - <<PY
import json
from pathlib import Path
out_dir = Path("${OUT_DIR}")
result_path = out_dir / "result.json"
try:
    data = json.loads(result_path.read_text(encoding="utf-8"))
    print(data.get("status", "UNKNOWN"))
    print(data.get("reason", ""))
except Exception as exc:  # pragma: no cover
    print("UNKNOWN")
    print(f"result_json_error:{exc}")
PY
}

status_reason=$(read_status_reason)
adapter_status=$(echo "${status_reason}" | sed -n '1p')
adapter_reason=$(echo "${status_reason}" | sed -n '2p')

check_clean || fail "dirty_repo_after_run"

echo "EVIDENCE_DIR=${OUT_DIR}"
if [[ "${adapter_status}" == "PASS" && ${adapter_rc} -eq 0 ]]; then
  echo "RESULT=PASS"
else
  # propagate adapter reason when available
  if [[ -n "${adapter_reason}" ]]; then
    echo "RESULT=FAIL reason=${adapter_reason}"
  else
    echo "RESULT=FAIL"
  fi
fi

exit ${adapter_rc}
