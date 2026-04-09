#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
EMITTER="${ROOT_DIR}/scripts/tools/w3_seal_payload_emit_and_deliver_v1.sh"
cd "${ROOT_DIR}"

if PLANE_WID="" TASK_ID="DOES_NOT_EXIST" bash "${EMITTER}" "DOES_NOT_EXIST" >/tmp/wid_resolve_case_a.txt 2>&1; then
  echo "RESULT=FAIL reason=expected_failure_missing"
  exit 1
fi
if ! rg -q "RESULT=FAIL reason=wid_not_found_in_ssot" /tmp/wid_resolve_case_a.txt 2>/dev/null; then
  if ! grep -q "RESULT=FAIL reason=wid_not_found_in_ssot" /tmp/wid_resolve_case_a.txt; then
    echo "RESULT=FAIL reason=unexpected_failure_reason"
    exit 1
  fi
fi

if PLANE_WID="" TASK_ID="W3-PROMPT-TEMPLATE-SSOT-001" bash "${EMITTER}" "W3-PROMPT-TEMPLATE-SSOT-001" >/tmp/wid_resolve_case_b.txt 2>&1; then
  echo "RESULT=FAIL reason=expected_stop_missing"
  exit 1
fi
WID_VALUE="$(python3 -c 'import json,re,sys; data=open("docs/mswea/contracts/plane_wid_map_w3_v1.md",encoding="utf-8").read(); m=re.findall(r"```json\s*(.*?)\s*```", data, flags=re.S); d=json.loads(m[0]) if m else {}; print(d.get("W3-PROMPT-TEMPLATE-SSOT-001",""))')"
if [[ "${#WID_VALUE}" -ne 36 ]]; then
  echo "RESULT=FAIL reason=wid_length_invalid"
  exit 1
fi
echo "WID_LEN=36"
echo "RESULT=PASS"
