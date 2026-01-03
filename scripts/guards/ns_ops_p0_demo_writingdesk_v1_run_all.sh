#!/usr/bin/env bash
set -euo pipefail

ROOT="$(git rev-parse --show-toplevel)"
cd "$ROOT"

echo "=== NS-OPS-P0-DEMO-WRITINGDESK-v1 | RUN_ALL ==="
echo "root=$ROOT"

echo
echo "=== STEP 1: P0 delivery gate ==="
bash scripts/guards/ns_p0_delivery_gate_v1_run_all.sh

INDEX_PATH="data/snapshots/snapshot_index.json"
if [[ ! -f "$INDEX_PATH" ]]; then
  echo "FAIL: snapshot index missing: $INDEX_PATH"
  exit 1
fi

echo
echo "=== STEP 2: latest snapshot ==="
python - <<'PY'
import json
from pathlib import Path

root = Path(".").resolve()
index_path = Path("data/snapshots/snapshot_index.json")
data = json.loads(index_path.read_text(encoding="utf-8"))
snapshots = data.get("snapshots") or []
if not snapshots:
    raise SystemExit("FAIL: snapshot index empty")
latest = snapshots[0]
snapshot_id = latest.get("snapshot_id", "")
snapshot_sha = latest.get("snapshot_sha256", "")
relative_path = latest.get("relative_path", "")
if not snapshot_id or not snapshot_sha or not relative_path:
    raise SystemExit("FAIL: latest snapshot entry missing required fields")
abs_path = (root / relative_path).resolve()
print(f"latest_snapshot_id={snapshot_id}")
print(f"latest_snapshot_sha256={snapshot_sha}")
print(f"latest_relative_path={relative_path}")
print(f"latest_abs_path={abs_path}")
PY

echo
echo "PASS"
exit 0
