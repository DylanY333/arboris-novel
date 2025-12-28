#!/usr/bin/env bash
set -euo pipefail

ROOT="$(git rev-parse --show-toplevel)"
cd "$ROOT"

TASK_ID="NS-UX-156-WritingDesk-API-ReadLatest-Smoke-v1"
BASE_URL="${BASE_URL:-http://127.0.0.1:8000}"
INDEX_URL="$BASE_URL/api/writingdesk/snapshots/index"

fail() {
  echo "FAIL: $1"
  exit 1
}

echo "=== ${TASK_ID} | RUN_ALL ==="
echo "root=$ROOT"
echo "BASE_URL=$BASE_URL"

echo
EVD_INDEX_JSON=""
if ! EVD_INDEX_JSON="$(curl -sS "$INDEX_URL")"; then
  fail "index endpoint failed: $INDEX_URL"
fi

LATEST_INFO=""
if ! LATEST_INFO="$(python - <<'PY'
import json
import sys

raw = sys.stdin.read()
try:
    data = json.loads(raw)
except json.JSONDecodeError as exc:
    print("JSON_ERROR")
    sys.exit(2)

snapshots = data.get("snapshots")
if not isinstance(snapshots, list) or not snapshots:
    print("NO_SNAPSHOTS")
    sys.exit(3)

latest = snapshots[0]
if not isinstance(latest, dict):
    print("INVALID_ENTRY")
    sys.exit(4)

snapshot_id = latest.get("snapshot_id")
sha256 = latest.get("snapshot_sha256")
producer_task_id = latest.get("producer_task_id")
created_at = latest.get("created_at") or "N/A"

if not snapshot_id or not sha256:
    print("MISSING_FIELDS")
    sys.exit(5)

print("\n".join([
    f"snapshot_id={snapshot_id}",
    f"sha8={sha256[:8]}",
    f"producer_task_id={producer_task_id or 'N/A'}",
    f"created_at={created_at}",
]))
PY
)"; then
  echo "$LATEST_INFO" | grep -q "JSON_ERROR" && fail "index JSON parse failed"
  echo "$LATEST_INFO" | grep -q "NO_SNAPSHOTS" && fail "snapshots list empty"
  echo "$LATEST_INFO" | grep -q "INVALID_ENTRY" && fail "latest entry invalid"
  echo "$LATEST_INFO" | grep -q "MISSING_FIELDS" && fail "latest entry missing fields"
  fail "index parsing failed"
fi

LATEST_SNAPSHOT_ID="$(printf "%s\n" "$LATEST_INFO" | sed -n 's/^snapshot_id=//p')"
if [[ -z "$LATEST_SNAPSHOT_ID" ]]; then
  fail "latest snapshot_id missing"
fi

SNAPSHOT_URL="$BASE_URL/api/writingdesk/snapshots/$LATEST_SNAPSHOT_ID"
if ! curl -sS "$SNAPSHOT_URL" >/dev/null; then
  fail "snapshot endpoint failed: $SNAPSHOT_URL"
fi

echo
printf "%s\n" "$LATEST_INFO" | sed 's/^/latest_/'

echo
PASS
exit 0
