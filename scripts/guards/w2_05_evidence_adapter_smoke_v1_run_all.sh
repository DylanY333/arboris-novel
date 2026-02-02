#!/usr/bin/env bash
# Wave2-05 Evidence adapter smoke test.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
ADAPTER="${ROOT}/scripts/tools/codex_cli/codex_evidence_to_sealed_payload_v1.py"
PAYLOAD_PATH="/tmp/w2_05_payload.json"
EVIDENCE_ROOT="${ROOT}/artifacts/codex_dryrun/W2-01"

fail() {
  echo "EVIDENCE_DIR=${EVIDENCE_DIR:-}" 
  echo "PAYLOAD_PATH=${PAYLOAD_PATH}"
  echo "RESULT=FAIL reason=$1"
  exit 1
}

branch="$(git -C "${ROOT}" rev-parse --abbrev-ref HEAD)"
head_sha="$(git -C "${ROOT}" rev-parse HEAD)"

echo "REPO_ROOT=${ROOT}"
echo "BRANCH=${branch} HEAD=${head_sha}"

if [[ ! -d "${EVIDENCE_ROOT}" ]]; then
  fail "no_evidence_dir"
fi

EVIDENCE_DIR="$(find "${EVIDENCE_ROOT}" -mindepth 1 -maxdepth 1 -type d -print0 | xargs -0 ls -dt 2>/dev/null | head -n 1)"
if [[ -z "${EVIDENCE_DIR}" ]]; then
  fail "no_evidence_dir"
fi

set +e
python3 "${ADAPTER}" --evidence-dir "${EVIDENCE_DIR}" --out "${PAYLOAD_PATH}"
adapter_rc=$?
set -e

if [[ ${adapter_rc} -ne 0 ]]; then
  fail "adapter_failed"
fi

validate_payload() {
  python3 - <<PY
import json
from pathlib import Path
payload_path = Path("${PAYLOAD_PATH}")
required = {
    "task_id",
    "dry_run",
    "guard_result",
    "commit_sha",
    "stdout_path",
    "diff_summary",
    "evidence",
    "created_at_utc",
}
try:
    data = json.loads(payload_path.read_text(encoding="utf-8"))
except Exception as exc:  # pragma: no cover
    print(f"payload_read_error:{exc}")
    raise SystemExit(1)
missing = sorted(required - set(data.keys()))
if missing:
    print("missing_keys:" + ",".join(missing))
    raise SystemExit(1)
if data.get("dry_run") is not True:
    print("dry_run_not_true")
    raise SystemExit(1)
print("ok")
PY
}

validation_result="$(validate_payload || true)"
if [[ "${validation_result}" != "ok" ]]; then
  fail "invalid_payload:${validation_result}"
fi

echo "EVIDENCE_DIR=${EVIDENCE_DIR}"
echo "PAYLOAD_PATH=${PAYLOAD_PATH}"
echo "RESULT=PASS"
