#!/usr/bin/env bash
set -euo pipefail

BASE_URL="${BASE_URL:-http://127.0.0.1:8000}"
INDEX_URL="${BASE_URL}/api/writingdesk/snapshots/index"

echo "=== NS-UX-156 | WritingDesk API ReadLatest Smoke v1 ==="
echo "base_url=${BASE_URL}"

INDEX_JSON="$(curl -sS "${INDEX_URL}")"

latest_entry="$(python - <<'PY' "$INDEX_JSON"
import json
import sys

raw = sys.argv[1]
data = json.loads(raw)
snapshots = data.get("snapshots")
if not isinstance(snapshots, list) or not snapshots:
    raise SystemExit("FAIL: no snapshots in index")

entry = snapshots[0]
if not isinstance(entry, dict):
    raise SystemExit("FAIL: latest entry not a dict")

snapshot_id = entry.get("snapshot_id")
snapshot_sha256 = entry.get("snapshot_sha256")
producer_task_id = entry.get("producer_task_id")
created_at = entry.get("created_at") or "N/A"

if not snapshot_id:
    raise SystemExit("FAIL: latest snapshot_id missing")
if not snapshot_sha256:
    raise SystemExit("FAIL: latest snapshot_sha256 missing")
if not producer_task_id:
    raise SystemExit("FAIL: latest producer_task_id missing")

print("\n".join([snapshot_id, snapshot_sha256, producer_task_id, created_at]))
PY
)"

latest_snapshot_id="$(printf "%s" "$latest_entry" | sed -n '1p')"
latest_sha="$(printf "%s" "$latest_entry" | sed -n '2p')"
latest_task_id="$(printf "%s" "$latest_entry" | sed -n '3p')"
latest_created_at="$(printf "%s" "$latest_entry" | sed -n '4p')"

SNAPSHOT_URL="${BASE_URL}/api/writingdesk/snapshots/${latest_snapshot_id}"
SNAPSHOT_JSON="$(curl -sS "${SNAPSHOT_URL}")"

python - <<'PY' "$SNAPSHOT_JSON"
import json
import sys

raw = sys.argv[1]
data = json.loads(raw)
if not isinstance(data, dict):
    raise SystemExit("FAIL: snapshot payload not a dict")
PY

echo "latest_snapshot_id=${latest_snapshot_id}"
echo "latest_sha8=${latest_sha:0:8}"
echo "latest_producer_task_id=${latest_task_id}"
echo "latest_created_at=${latest_created_at}"
echo "PASS"
