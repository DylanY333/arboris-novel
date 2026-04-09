#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
TASK_ID="W3-PREAPPROVE-SMOKE-001"

cd "${ROOT}"

l2b_out="$(TASK_ID="${TASK_ID}" TARGET_FILE="docs/UPGRADE.md" bash scripts/tools/w3_l2b_prepare_v1.sh 2>&1)"
if ! echo "${l2b_out}" | rg -q "^RESULT=PASS"; then
  echo "${l2b_out}"
  echo "RESULT=FAIL reason=l2b_prepare_failed"
  exit 1
fi

l2b_dir="$(echo "${l2b_out}" | rg -m1 '^L2B_DIR=' | cut -d= -f2- || true)"
if [[ -z "${l2b_dir}" || ! -d "${l2b_dir}" ]]; then
  echo "RESULT=FAIL reason=missing_l2b_dir"
  exit 1
fi

gate_out="$(bash scripts/tools/w3_preapprove_gate_v1.sh "${l2b_dir}" 2>&1 || true)"
if ! echo "${gate_out}" | rg -q "^PREAPPROVE_OK="; then
  echo "${gate_out}"
  echo "RESULT=FAIL reason=missing_preapprove_marker"
  exit 1
fi

receipt="$(echo "${gate_out}" | rg -m1 '^PREAPPROVE_RECEIPT_PATH=' | cut -d= -f2- || true)"
if [[ -z "${receipt}" || ! -s "${receipt}" ]]; then
  echo "${gate_out}"
  echo "RESULT=FAIL reason=missing_receipt"
  exit 1
fi

python3 - <<'PY' "${receipt}"
import json,sys
data=json.load(open(sys.argv[1]))
for k in ("ok","reason","evidence_paths","schema"):
    if k not in data:
        raise SystemExit(1)
print("PREAPPROVE_RECEIPT_OK=true")
PY

echo "RESULT=PASS"
