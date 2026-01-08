#!/usr/bin/env bash
set -euo pipefail

source scripts/guards/_lib/mswea_guard_preamble_v1.sh

echo "TASK_ID=MSWEA-ROADMAP-R2-002"

policy="FAIL"
exit_code=1

tmp_dir="$(mktemp -d)"
trap 'rm -rf "$tmp_dir"' EXIT

mkdir -p "$tmp_dir/artifacts/mswea/roadmap"
cat > "$tmp_dir/artifacts/mswea/roadmap/snapshot_v1.json" <<'JSON'
{
  "schema_version": "snapshot_v1",
  "modules": [
    {"module_id": "core", "name": "Core", "progress": {"done": 0, "total": 1}}
  ],
  "tasks": [
    {"task_id": "T-1", "module_id": "core", "title": "Task 1", "status": "BLOCKED"}
  ]
}
JSON

cat > "$tmp_dir/artifacts/mswea/roadmap/ledger_v1.jsonl" <<'JSONL'
{"task_id":"T-1","event_type":"BLOCKED","result":"BLOCKED"}
JSONL

if MSWEA_BASE_DIR="$tmp_dir" python3 scripts/tools/mswea_status_v1.py | rg -n "Modules|Blocked|Ledger" >/dev/null; then
  policy="PASS"
  exit_code=0
fi

echo "POLICY_MSWEA_ROADMAP_R2_002=${policy}"
echo "exit=${exit_code}"
exit "$exit_code"
