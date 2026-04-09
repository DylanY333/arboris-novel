#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
REPORTER="${ROOT_DIR}/scripts/tools/w3_audit_report_from_plane_v1.py"

TMP_DIR="/tmp/w3_audit_report_smoke_v1"
rm -rf "${TMP_DIR}"
mkdir -p "${TMP_DIR}"

fixture="${TMP_DIR}/audit.json"
cat > "${fixture}" <<'JSON'
[
  {
    "task_id": "T-001",
    "plane_wid": "W-001",
    "state_name": "Done",
    "project_name": "Alpha",
    "labels": ["allow:auto-code"]
  },
  {
    "task_id": "T-002",
    "plane_wid": "W-002",
    "state_name": "Idea",
    "project_name": "Beta",
    "labels": []
  }
]
JSON

report_out="$(${REPORTER} --local-audit "${fixture}" 2>&1)"
if ! echo "${report_out}" | grep -q "RESULT=PASS"; then
  echo "RESULT=FAIL"
  exit 1
fi

report_path="$(echo "${report_out}" | grep -E "^REPORT_PATH=" | tail -n 1 | cut -d= -f2-)"
if [[ -z "${report_path}" || ! -f "${report_path}" ]]; then
  echo "RESULT=FAIL"
  exit 1
fi

required_headers=(
  "## Totals"
  "## Breakdown by Project"
  "## Breakdown by State"
  "## Unfinished Tasks"
  "## Gap Diagnosis"
  "## Next Plan"
)
for header in "${required_headers[@]}"; do
  if ! grep -q "${header}" "${report_path}"; then
    echo "RESULT=FAIL"
    exit 1
  fi
done

echo "RESULT=PASS"
