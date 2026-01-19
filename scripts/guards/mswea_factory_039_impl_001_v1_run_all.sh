#!/usr/bin/env bash
set -euo pipefail

source scripts/guards/_lib/mswea_guard_preamble_v1.sh

echo "TASK_ID=FACTORY-039-IMPL-001"

policy="FAIL"
exit_code=1

tmp_factory="$(pwd)/.tmp_factory_039"
tmp_station="$(pwd)/.tmp_station_039"
cleanup() {
  rm -rf "${tmp_factory}" "${tmp_station}"
}
trap cleanup EXIT

if python3 -m pytest -q -o addopts= tools/mswea/tests/test_mswea_factory_seal_exec_v1.py; then
  mkdir -p "${tmp_station}/.git"
  python3 scripts/tools/mswea_factory_init_v1.py --root "${tmp_factory}"

  python3 - <<'PY'
import json
from pathlib import Path

factory_root = Path(".tmp_factory_039").resolve()
queue_dir = factory_root / "decision_inbox" / "seal_queue"
queue_dir.mkdir(parents=True, exist_ok=True)
payload = {
    "schema": "factory_seal_request_v1",
    "request_id": "REQ-039",
    "repo": "arboris-novel-v1.1.0-enhanced",
    "git_station_root": str(Path(".tmp_station_039").resolve()),
    "source_branch": "task/next",
    "merge_chain": ["ci/finalized", "main"],
    "tag": {"name": "mswea-factory-v2.4", "message": "seal"},
    "guards": [],
}
(queue_dir / "REQ-039.json").write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
PY

  output="$(python3 scripts/tools/mswea_factory_seal_exec_v1.py --factory-root "${tmp_factory}")"
  if printf '%s' "${output}" | rg -n "SEAL_EXEC_VERSION=v1|SEAL_EXEC_MODE=DRY_RUN" >/dev/null; then
    if rg -n "git -C ${tmp_station}" "${tmp_factory}/artifacts/audit/seal_exec_v1.jsonl" >/dev/null; then
      policy="PASS"
      exit_code=0
    fi
  fi
fi

echo "POLICY_FACTORY_039_IMPL_001=${policy}"
echo "exit=${exit_code}"
exit "${exit_code}"
