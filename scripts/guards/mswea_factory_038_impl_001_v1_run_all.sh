#!/usr/bin/env bash
set -euo pipefail

source scripts/guards/_lib/mswea_guard_preamble_v1.sh

echo "TASK_ID=FACTORY-038-IMPL-001"

policy="FAIL"
exit_code=1

tmp_factory="$(pwd)/.tmp_factory_038"
cleanup() {
  rm -rf "${tmp_factory}"
}
trap cleanup EXIT

if python3 -m pytest -q -o addopts= tools/mswea/tests/test_mswea_factory_seal_inbox_v1.py; then
  python3 scripts/tools/mswea_factory_init_v1.py --root "${tmp_factory}"

  python3 - <<'PY'
import json
from pathlib import Path

factory_root = Path(".tmp_factory_038").resolve()
requests_dir = factory_root / "decision_inbox" / "seal_requests"
requests_dir.mkdir(parents=True, exist_ok=True)
payload = {
    "schema": "factory_seal_request_v1",
    "request_id": "REQ-038",
    "repo": "arboris-novel-v1.1.0-enhanced",
    "git_station_root": "/tmp/git-station",
    "source_branch": "task/next",
    "merge_chain": ["ci/finalized", "main"],
    "tag": {"name": "mswea-factory-v2.4", "message": "seal"},
    "guards": [],
}
(requests_dir / "REQ-038.ready.json").write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
PY

  output="$(python3 scripts/tools/mswea_factory_seal_inbox_v1.py --factory-root "${tmp_factory}")"
  if printf '%s' "${output}" | rg -n "SEAL_INBOX_VERSION=v1|SEAL_REQUESTS_FOUND=" >/dev/null; then
    if [ -f "${tmp_factory}/decision_inbox/seal_queue/REQ-038.json" ]; then
      policy="PASS"
      exit_code=0
    fi
  fi
fi

echo "POLICY_FACTORY_038_IMPL_001=${policy}"
echo "exit=${exit_code}"
exit "${exit_code}"
