#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
TOOL="${ROOT}/scripts/tools/w3_progress_reconcile_v1.py"
OUT_DIR="${ROOT}/artifacts/reconcile"
REPORT="${OUT_DIR}/reconcile.report.json"
SUMMARY="${OUT_DIR}/reconcile.summary.md"

echo "=== W3-PROGRESS-RECONCILE-v1 | RUN_ALL ==="
echo "root=${ROOT}"

if [[ ! -x "${TOOL}" ]]; then
  chmod +x "${TOOL}" 2>/dev/null || true
fi
[[ -f "${TOOL}" ]] || { echo "RESULT=FAIL reason=missing_reconcile_tool"; exit 2; }

bash "${ROOT}/scripts/guards/ns_scope_guard_v1_run_all.sh" >/dev/null

python3 "${TOOL}"

[[ -f "${REPORT}" ]] || { echo "RESULT=FAIL reason=missing_report_json"; exit 2; }
[[ -f "${SUMMARY}" ]] || { echo "RESULT=FAIL reason=missing_summary_md"; exit 2; }

python3 - <<'PY' "${REPORT}"
import json
import sys
from pathlib import Path

path = Path(sys.argv[1])
data = json.loads(path.read_text(encoding="utf-8"))
required = ["artifact_only", "wid_only", "registry_only", "evidence_complete", "stats"]
missing = [k for k in required if k not in data]
if missing:
    print(f"RESULT=FAIL reason=missing_required_keys:{','.join(missing)}")
    raise SystemExit(2)
print("RESULT=PASS")
PY
