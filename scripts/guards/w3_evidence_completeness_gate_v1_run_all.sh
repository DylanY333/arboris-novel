#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
TOOL="${ROOT}/scripts/tools/w3_evidence_completeness_gate_v1.py"
REPORT="${ROOT}/artifacts/reconcile/reconcile.report.json"
FAIL_DIR="${ROOT}/artifacts/w3_evidence_gate/failures"

echo "=== W3-EVIDENCE-COMPLETENESS-GATE-v1 | RUN_ALL ==="
echo "root=${ROOT}"

bash "${ROOT}/scripts/guards/ns_scope_guard_v1_run_all.sh" >/dev/null

[[ -f "${TOOL}" ]] || { echo "RESULT=FAIL reason=missing_gate_tool"; exit 2; }
[[ -f "${REPORT}" ]] || { echo "RESULT=FAIL reason=reconcile_report_missing"; exit 2; }

set +e
out="$(python3 "${TOOL}" 2>&1)"
rc=$?
set -e
echo "${out}"

if [[ ${rc} -ne 0 ]]; then
  latest="$(ls -dt "${FAIL_DIR}"/* 2>/dev/null | head -n 1 || true)"
  if [[ -z "${latest}" ]]; then
    echo "RESULT=FAIL reason=gate_failed_without_receipt"
    exit 2
  fi
  exit ${rc}
fi

checked="$(echo "${out}" | rg '^CHECKED_COUNT=' | tail -n1 | cut -d= -f2 || echo 0)"
if [[ "${checked}" == "0" ]]; then
  echo "RESULT=FAIL reason=checked_count_zero"
  exit 2
fi

echo "RESULT=PASS"
