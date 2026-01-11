#!/usr/bin/env bash
set -euo pipefail

source scripts/guards/_lib/mswea_guard_preamble_v1.sh

echo "TASK_ID=FACTORY-040-IMPL-001"

policy="FAIL"
exit_code=1

tmp_factory="$(pwd)/.tmp_factory_040"
cleanup() {
  rm -rf "${tmp_factory}"
}
trap cleanup EXIT

if python3 -m pytest -q -o addopts= tools/mswea/tests/test_mswea_factory_seal_gate_orchestrator_v1.py \
  && python3 -m pytest -q -o addopts= tools/mswea/tests/test_mswea_factory_seal_gate_state_v1.py; then
  python3 scripts/tools/mswea_factory_init_v1.py --root "${tmp_factory}"

  python3 - <<'PY'
import json
from pathlib import Path

factory_root = Path(".tmp_factory_040").resolve()
station_root = factory_root / "station"
station_root.mkdir(parents=True, exist_ok=True)

dashboards = factory_root / "dashboards"
dashboards.mkdir(parents=True, exist_ok=True)
plan = {
    "schema_version": "apply_window_plan_v2",
    "generated_at": "2025-01-01T00:00:00Z",
    "project_id": "demo",
    "apply_window": "1",
    "station_allowlist": [],
    "stations_targeted": [{"station_id": "default", "git_station_root": str(station_root)}],
    "status": "READY",
    "reason": "test",
}
(dashboards / "apply_window_plan_v2.json").write_text(json.dumps(plan, indent=2) + "\n", encoding="utf-8")

approvals = dashboards / "approvals"
approvals.mkdir(parents=True, exist_ok=True)
approval = {"approval_id": "REQ-040", "approve": True, "status": "APPROVED"}
(approvals / "REQ-040.json").write_text(json.dumps(approval, indent=2) + "\n", encoding="utf-8")

requests_dir = factory_root / "decision_inbox" / "seal_requests"
requests_dir.mkdir(parents=True, exist_ok=True)
payload = {
    "schema": "factory_seal_request_v1",
    "request_id": "REQ-040",
    "repo": "arboris-novel-v1.1.0-enhanced",
    "git_station_root": str(station_root),
    "source_branch": "task/next",
    "merge_chain": ["ci/finalized", "main"],
    "tag": {"name": "mswea-factory-v2.4", "message": "seal"},
    "guards": [],
}
(requests_dir / "REQ-040.ready.json").write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
PY

  output="$(python3 scripts/tools/mswea_factory_seal_gate_orchestrator_v1.py --factory-root "${tmp_factory}")"
  if printf '%s' "${output}" | rg -n "SEAL_GATE_VERSION=v1|SEAL_READY=1" >/dev/null; then
    if [ -f "${tmp_factory}/decision_inbox/seal_queue/REQ-040.json" ]; then
      policy="PASS"
      exit_code=0
    fi
  fi
fi

echo "POLICY_FACTORY_040_IMPL_001=${policy}"
echo "exit=${exit_code}"
exit "${exit_code}"
