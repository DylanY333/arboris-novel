#!/usr/bin/env bash
# W2-07B offline dry-run smoke test.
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

check_clean || fail "dirty_repo_before_run"

adapter_log="$(mktemp)"
set +e
W2_DRYRUN_MODE=offline python3 "${ADAPTER}" --job-path "${JOB_PATH}" --out-dir "${OUT_DIR}" --offline >"${adapter_log}" 2>&1
adapter_rc=$?
set -e

cat "${adapter_log}"
rm -f "${adapter_log}"

if [[ ! -d "${OUT_DIR}" ]]; then
  fail "missing_evidence_dir"
fi

required=(
  "exec.stdout.txt"
  "exec.stderr.txt"
  "exec.exitcode.txt"
  "job.json"
  "result.json"
  "job_prompt.txt"
  "proposed_diff.patch"
  "analysis.txt"
  "confidence.json"
  "planned_actions.txt"
)
for f in "${required[@]}"; do
  if [[ ! -f "${OUT_DIR}/${f}" ]]; then
    fail "missing_evidence_${f}"
  fi
done

mode_check="$(python3 - <<PY
import json
from pathlib import Path
result_path = Path("${OUT_DIR}") / "result.json"
try:
    data = json.loads(result_path.read_text(encoding="utf-8"))
except Exception:
    print("result_json_error")
    raise SystemExit(1)
print(data.get("mode", ""))
PY
)" || true

if [[ "${mode_check}" != "offline_dryrun" ]]; then
  fail "invalid_mode"
fi

check_clean || fail "dirty_repo_after_run"

echo "EVIDENCE_DIR=${OUT_DIR}"
if [[ ${adapter_rc} -eq 0 ]]; then
  echo "RESULT=PASS"
else
  echo "RESULT=FAIL"
fi

exit ${adapter_rc}
