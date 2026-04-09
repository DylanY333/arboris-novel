#!/usr/bin/env bash
set -euo pipefail

TASK_ID="${TASK_ID:-${1:-}}"
if [[ -z "${TASK_ID}" ]]; then
  echo "RESULT=FAIL reason=missing_task_id" >&2
  exit 1
fi

ROOT="${HOME}/plane_import/processed_reports/seal_writeback"
if [[ ! -d "${ROOT}" ]]; then
  echo "RESULT=FAIL reason=missing_seal_writeback_root" >&2
  exit 1
fi

STATUS_FILE="$(find "${ROOT}" -type f -name "*${TASK_ID}.status.json" | sort | tail -n 1 || true)"
if [[ -z "${STATUS_FILE}" ]]; then
  echo "RESULT=FAIL reason=missing_status_file" >&2
  exit 1
fi

status="$(python3 - <<'PY' "${STATUS_FILE}"
import json,sys
p=sys.argv[1]
d=json.load(open(p, encoding='utf-8'))
ok=d.get('ok') is True
state=d.get('state_target_name')
comment_ok=d.get('comment_ok') is True
print('ok=true' if ok else 'ok=false')
print('state='+str(state))
print('comment_ok=true' if comment_ok else 'comment_ok=false')
PY
)"

echo "STATUS_FILE=${STATUS_FILE}"
echo "${status}" | sed -n '1,5p'
echo "${status}" | grep -q '^ok=true$' || { echo "RESULT=FAIL reason=status_not_ok"; exit 1; }
echo "${status}" | grep -q '^state=Done (Sealed)$' || { echo "RESULT=FAIL reason=state_not_done_sealed"; exit 1; }
echo "${status}" | grep -q '^comment_ok=true$' || { echo "RESULT=FAIL reason=comment_not_ok"; exit 1; }

echo "RESULT=PASS mac_b_done_sealed_verified=true"
