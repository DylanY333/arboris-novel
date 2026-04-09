#!/usr/bin/env bash
set -euo pipefail

STATE_DIR="${NS_STATE_DIR_OVERRIDE:-artifacts/mswea/state}"
CURRENT_TASK_ID=""

while [[ $# -gt 0 ]]; do
  case "$1" in
    --state-dir)
      STATE_DIR="$2"
      shift 2
      ;;
    --current-task-id)
      CURRENT_TASK_ID="$2"
      shift 2
      ;;
    *)
      echo "RESUME_GUARD_ERROR=unsupported_arg"
      exit 1
      ;;
  esac
done

python3 - "$STATE_DIR" "$CURRENT_TASK_ID" <<'PY'
from __future__ import annotations

import json
import sys
from pathlib import Path

state_dir = Path(sys.argv[1])
current_task_id = sys.argv[2].strip()

if not state_dir.exists():
    print("RESUME_REQUIRED=0")
    sys.exit(0)

candidates = []
for path in sorted(state_dir.glob("*.task_state.json")):
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        continue
    if payload.get("resume_required") and payload.get("current_step") != "seal":
        candidates.append((str(payload.get("updated_at", "")), path.name, payload, path))

if not candidates:
    print("RESUME_REQUIRED=0")
    sys.exit(0)

_, _, payload, path = sorted(candidates)[0]
print("RESUME_REQUIRED=1")
print(f"RESUME_TASK_ID={payload.get('task_id', '')}")
print(f"RESUME_STEP={payload.get('current_step', '')}")
print(f"RESUME_STATE_FILE={path}")
if current_task_id and current_task_id == payload.get("task_id", ""):
    print("RESUME_MATCH_CURRENT_TASK=1")
sys.exit(2)
PY
