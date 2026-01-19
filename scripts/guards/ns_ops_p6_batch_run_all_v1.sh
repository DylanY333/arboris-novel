#!/usr/bin/env bash
set -euo pipefail

usage() {
  cat <<'USAGE'
NS-OPS-P6-BATCH-RUN-ALL v1

Usage:
  scripts/guards/ns_ops_p6_batch_run_all_v1.sh [--help]

Runs P6-001..P6-006 evidence steps with addopts-neutralized pytest.
USAGE
}

if [[ "${1:-}" == "--help" || "${1:-}" == "-h" ]]; then
  usage
  exit 0
fi

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "${ROOT}"

echo "=== NS-OPS-P6-BATCH-RUN-ALL-v1 | RUN_ALL ==="
echo "root=${ROOT}"

echo
echo "=== STEP: P6-001 test_advice_feedback_event_v1 ==="
pytest -q -o addopts= backend/tests/advice/test_advice_feedback_event_v1.py

echo
echo "=== STEP: P6-002 test_advice_feedback_api_v1 ==="
pytest -q -o addopts= backend/tests/advice/test_advice_feedback_api_v1.py

echo
echo "=== STEP: P6-003 test_advice_feedback_audit_logger_v1 ==="
pytest -q -o addopts= backend/tests/advice/test_advice_feedback_audit_logger_v1.py

echo
echo "=== STEP: P6-004 test_advice_feedback_single_shot_v1 ==="
pytest -q -o addopts= backend/tests/advice/test_advice_feedback_single_shot_v1.py

echo
echo "=== STEP: P6-005 test_p6_advice_feedback_smoke_v1 ==="
pytest -q -o addopts= backend/tests/advice/test_p6_advice_feedback_smoke_v1.py

echo
echo "=== STEP: P6-006 meta guard observe ==="
bash scripts/guards/ns_evidence_meta_guard_v1_run_all.sh

echo
echo "=== NS-OPS-P6-BATCH-RUN-ALL-v1 | PASS ==="
EOF
chmod +x scripts/guards/ns_ops_p6_batch_run_all_v1.sh
