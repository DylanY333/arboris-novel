#!/usr/bin/env bash
set -euo pipefail

source scripts/guards/_lib/mswea_guard_preamble_v1.sh

echo "TASK_ID=FACTORY-027-IMPL-001"

policy="FAIL"
exit_code=1

tmp_factory="$(pwd)/.tmp_factory"
cleanup() {
  rm -rf "${tmp_factory}"
}
trap cleanup EXIT

if python3 -m pytest -q -o addopts= tools/mswea/tests/test_mswea_factory_metrics_v1.py; then
  mkdir -p "${tmp_factory}"
  cat > "${tmp_factory}/roadmap_snapshot_v1.json" <<'JSON'
{
  "tasks": [
    {"task_id": "A", "status": "READY"},
    {"task_id": "B", "status": "BLOCKED"},
    {"task_id": "C", "status": "FAILED"},
    {"task_id": "D", "status": "DONE"}
  ]
}
JSON
  cat > "${tmp_factory}/task_ledger_v1.json" <<'JSON'
[
  {"task_id": "A", "event": "ENQUEUED", "timestamp": "2024-01-01T00:00:00+00:00"},
  {"task_id": "A", "event": "APPLIED", "timestamp": "2024-01-01T01:00:00+00:00"},
  {"task_id": "C", "event": "FAIL", "timestamp": "2024-01-01T00:00:00+00:00"},
  {"task_id": "C", "event": "FIXED", "timestamp": "2024-01-01T02:00:00+00:00"}
]
JSON
  output="$(python3 scripts/tools/mswea_factory_metrics_v1.py --factory-root "${tmp_factory}")"
  json_path="${tmp_factory}/dashboards/factory_metrics_weekly_v1.json"
  md_path="${tmp_factory}/dashboards/factory_metrics_weekly_v1.md"
  if printf '%s' "${output}" | rg -n "total_tasks=4|ready_tasks=1|blocked_tasks=1|failed_tasks=1" >/dev/null; then
    if [[ -f "${json_path}" && -f "${md_path}" ]]; then
      policy="PASS"
      exit_code=0
    fi
  fi
fi

echo "POLICY_FACTORY_027=${policy}"
echo "exit=${exit_code}"
exit "${exit_code}"
