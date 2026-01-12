#!/usr/bin/env bash
set -euo pipefail

source scripts/guards/_lib/mswea_guard_preamble_v1.sh

echo "TASK_ID=FACTORY-056-IMPL-001"

policy="FAIL"
exit_code=1

if python3 -m pytest -q -o addopts= tools/mswea/tests/test_mswea_factory_seal_feedback_v1.py; then
  tmp_factory="$(pwd)/.tmp_factory_056"
  rm -rf "${tmp_factory}"
  mkdir -p "${tmp_factory}/artifacts/audit" "${tmp_factory}/dashboards"
  cat > "${tmp_factory}/artifacts/audit/seal_worker_v1.jsonl" <<'JSONL'
{"request_id": "REQ-1", "decision": "done", "timestamp": "2025-01-01T00:00:00Z", "reason_code": "ok"}
JSONL

  python3 scripts/tools/mswea_factory_seal_feedback_v1.py --factory-root "${tmp_factory}" >/dev/null
  if [ -f "${tmp_factory}/dashboards/factory_seal_status_v1.json" ] && [ -f "${tmp_factory}/dashboards/factory_seal_status_v1.md" ]; then
    policy="PASS"
    exit_code=0
  fi
fi

echo "POLICY_FACTORY_056_IMPL_001=${policy}"
echo "exit=${exit_code}"
exit "${exit_code}"
