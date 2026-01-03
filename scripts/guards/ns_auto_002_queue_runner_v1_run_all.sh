#!/usr/bin/env bash
set -euo pipefail

echo "=== NS-AUTO-002-Queue-Runner-v1 | RUN_ALL ==="

ROOT="$(git rev-parse --show-toplevel)"
cd "$ROOT"

echo "root=$ROOT"

echo "=== EVD-0 prepare fixtures ==="
mkdir -p artifacts/inbox artifacts/task_queue

cat > artifacts/inbox/guard_fail_stdout.txt <<'EOF'
=== SOME GUARD ===
FAIL: something broke
exit=1
scripts/guards/ns_example_guard_v1_run_all.sh
EOF

echo "=== EVD-1 run queue runner ==="
python3 scripts/auto/queue_runner_v1.py

echo "=== EVD-2 verify outputs ==="
CNT="$(ls -1 artifacts/task_queue/*.json 2>/dev/null | wc -l | tr -d ' ')"
echo "task_queue_json_count=$CNT"
if [[ "$CNT" -lt 1 ]]; then
  echo "FAIL: expected at least 1 task queue json"
  exit 1
fi

LATEST="$(ls -1t artifacts/task_queue/*.json | head -n 1)"
echo "latest=$LATEST"

python3 - "$LATEST" <<'PY'
import json
import sys

p = sys.argv[1]
data = json.load(open(p, "r", encoding="utf-8"))

required = [
    "task_id",
    "task_type",
    "source",
    "detected_signal",
    "allowed_paths",
    "forbidden_paths",
    "agent_allowed",
    "status",
]
missing = [k for k in required if k not in data]
if missing:
    print("FAIL: missing keys:", missing)
    raise SystemExit(1)

if data["status"] != "QUEUED":
    print("FAIL: status must be QUEUED")
    raise SystemExit(1)

print("OK: queue item schema minimal keys present")
PY

echo "=== PASS ==="
