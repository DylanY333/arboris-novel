#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "${ROOT}"

echo "=== NS-OPS-P6-PHASE1-BATCH-RUN-ALL-v1 | RUN_ALL ==="
echo "root=${ROOT}"
echo "PYTEST=pytest -q -o addopts="

run_step () {
  local name="$1"
  shift
  echo
  echo "=== STEP: ${name} ==="
  set +e
  "$@"
  local ec=$?
  set -e
  echo "step_exit=${ec}"
  if [[ $ec -ne 0 ]]; then
    echo "FAIL: ${name}"
    exit $ec
  fi
  echo "PASS: ${name}"
}

# P6-101
run_step "P6-101 test_advice_feedback_reason_v1" \
  pytest -q -o addopts= backend/tests/advice/test_advice_feedback_reason_v1.py

# P6-102
run_step "P6-102 test_advice_category_v1" \
  pytest -q -o addopts= backend/tests/advice/test_advice_category_v1.py

# P6-103
run_step "P6-103 test_advice_feedback_api_reason_category_v1" \
  pytest -q -o addopts= backend/tests/advice/test_advice_feedback_api_reason_category_v1.py

# P6-104
run_step "P6-104 test_advice_feedback_metrics_v1" \
  pytest -q -o addopts= backend/tests/advice/test_advice_feedback_metrics_v1.py

# P6-105
run_step "P6-105 test_advice_metrics_api_v1" \
  pytest -q -o addopts= backend/tests/advice/test_advice_metrics_api_v1.py

# P6-106
run_step "P6-106 test_advice_feedback_audit_export_v1" \
  pytest -q -o addopts= backend/tests/advice/test_advice_feedback_audit_export_v1.py

# P6-107
run_step "P6-107 test_p6_phase1_smoke_v1" \
  pytest -q -o addopts= backend/tests/advice/test_p6_phase1_smoke_v1.py

# P6-108
run_step "P6-108 meta guard observe" \
  bash scripts/guards/ns_evidence_meta_guard_v1_run_all.sh

echo
echo "=== P6 Policy Lines (filtered) ==="
bash scripts/guards/ns_evidence_meta_guard_v1_run_all.sh | rg -n "P6 Phase1|P6 Feedback|POLICY_P6_|exit=" || true

echo
echo "=== NS-OPS-P6-PHASE1-BATCH-RUN-ALL-v1 | PASS ==="
