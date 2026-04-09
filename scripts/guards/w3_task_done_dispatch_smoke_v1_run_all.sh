#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "${ROOT}"

TASK_ID="W3-TASK-DONE-DISPATCH-SMOKE-001"
out="$(TASK_ID="${TASK_ID}" bash scripts/tools/w3_task_done_dispatch_v1.sh 2>&1 || true)"

if ! echo "${out}" | rg -q "^TASK_ID=${TASK_ID}$"; then
  echo "${out}"
  echo "RESULT=FAIL reason=missing_task_marker"
  exit 1
fi
if ! echo "${out}" | rg -q "^DISPATCH_OK=false$"; then
  echo "${out}"
  echo "RESULT=FAIL reason=unexpected_dispatch_ok"
  exit 1
fi
if ! echo "${out}" | rg -q "^DISPATCH_REASON=missing_l3_dir$"; then
  echo "${out}"
  echo "RESULT=FAIL reason=unexpected_reason"
  exit 1
fi
if ! echo "${out}" | rg -q "^RESULT=PASS$"; then
  echo "${out}"
  echo "RESULT=FAIL reason=missing_result_pass"
  exit 1
fi

TASK_ID_OK="W3-TASK-DONE-DISPATCH-SMOKE-OK-001"
TS="20990101T000000Z"
L3_DIR="artifacts/w3_l3/${TASK_ID_OK}/${TS}"
mkdir -p "${L3_DIR}"
cat > "${L3_DIR}/result.txt" <<'EOF'
RESULT=PASS
EOF
cat > "${L3_DIR}/gates.stdout.txt" <<'EOF'
stub gate g0: no-op (offline validation)
stub gate g1: no-op (offline validation)
G2_RESULT=PASS
G3_RESULT=PASS
EOF
echo "smk1234" > "${L3_DIR}/commit_sha.txt"

out_ok="$(TASK_ID="${TASK_ID_OK}" bash scripts/tools/w3_task_done_dispatch_v1.sh 2>&1 || true)"
if ! echo "${out_ok}" | rg -q "^DISPATCH_OK=true$"; then
  echo "${out_ok}"
  echo "RESULT=FAIL reason=expected_dispatch_ok_true"
  exit 1
fi
if ! echo "${out_ok}" | rg -q "^DISPATCH_REASON=ok$"; then
  echo "${out_ok}"
  echo "RESULT=FAIL reason=expected_dispatch_reason_ok"
  exit 1
fi

receipt_path="$(echo "${out_ok}" | rg -m1 '^TASK_DONE_RECEIPT=' | cut -d= -f2- || true)"
seal_path="$(echo "${out_ok}" | rg -m1 '^SEAL_PAYLOAD=' | cut -d= -f2- || true)"
handoff_path="$(echo "${out_ok}" | rg -m1 '^HANDOFF_OUT_PATH=' | cut -d= -f2- || true)"
if [[ -z "${receipt_path}" || ! -s "${receipt_path}" ]]; then
  echo "${out_ok}"
  echo "RESULT=FAIL reason=missing_task_done_receipt"
  exit 1
fi
if [[ -z "${seal_path}" || ! -s "${seal_path}" ]]; then
  echo "${out_ok}"
  echo "RESULT=FAIL reason=missing_seal_payload"
  exit 1
fi
if [[ -z "${handoff_path}" || ! -s "${handoff_path}" ]]; then
  echo "${out_ok}"
  echo "RESULT=FAIL reason=missing_handoff_out_path"
  exit 1
fi

echo "RESULT=PASS"
