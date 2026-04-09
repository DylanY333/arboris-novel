#!/usr/bin/env bash
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
SUMMARY_TOOL="$REPO_ROOT/scripts/tools/w3_ops_alert_summary_v1.py"
SUMMARY_ROOT="$REPO_ROOT/artifacts/w3_alerts/summary"

if git -C "$REPO_ROOT" status --porcelain | rg -n ".+" >/dev/null 2>&1; then
  echo "RESULT=FAIL reason=repo_dirty_before"
  exit 1
fi

FIXTURE_ROOT="/tmp/w3_alert_fixture"
rm -rf "$FIXTURE_ROOT"
mkdir -p "$FIXTURE_ROOT/20260204T000000Z"
cat > "$FIXTURE_ROOT/20260204T000000Z/alert.json" <<'JSON'
{
  "ts_utc": "20260204T000000Z",
  "round_start": "2026-02-04T00:00:00Z",
  "round_end": "2026-02-04T00:00:10Z",
  "mode": "auto",
  "overall": "OK",
  "signals": {
    "puller_result": "PASS",
    "pull_tasks_found": 0,
    "generator_result": "PASS",
    "l2b_created": 0,
    "l3_result": "PASS",
    "l3_commits": 0,
    "l4_result": "PASS",
    "l4_writebacks_ok": 0,
    "drive_sender_result": "NOOP",
    "drive_delivery_ok": true
  },
  "reasons": [],
  "raw_tail_path": ""
}
JSON

python3 "$SUMMARY_TOOL" --mac-a-root "$FIXTURE_ROOT"

LATEST_DIR="$(ls -dt "$SUMMARY_ROOT"/*/ 2>/dev/null | head -n 1 || true)"
if [ -z "$LATEST_DIR" ]; then
  echo "RESULT=FAIL reason=summary_dir_missing"
  exit 1
fi
parse_ok="false"
for _ in 1 2 3; do
  if python3 - <<PY
import json,sys
from pathlib import Path
summary = Path("$LATEST_DIR/summary.json")
latest = Path("$SUMMARY_ROOT/latest.json")
try:
    json.loads(summary.read_text(encoding="utf-8"))
    json.loads(latest.read_text(encoding="utf-8"))
except Exception:
    sys.exit(1)
PY
  then
    parse_ok="true"
    break
  fi
  sleep 1
done
if [ "$parse_ok" != "true" ]; then
  echo "RESULT=FAIL reason=json_invalid"
  exit 1
fi

echo "RESULT=PASS"

if git -C "$REPO_ROOT" status --porcelain | rg -n ".+" >/dev/null 2>&1; then
  echo "RESULT=FAIL reason=repo_dirty_after"
  exit 1
fi

exit 0
