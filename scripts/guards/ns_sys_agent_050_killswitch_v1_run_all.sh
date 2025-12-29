#!/usr/bin/env bash
set -euo pipefail

ROOT="$(git rev-parse --show-toplevel)"
cd "$ROOT"

BRIDGE="scripts/agent_bridge/mswea_bridge_v1.sh"
TASK_ID="NS-SYS-AGENT-050"
EVID_DIR="artifacts/run/${TASK_ID}"

if [ ! -x "$BRIDGE" ]; then
  echo "FAIL: missing bridge: $BRIDGE" >&2
  exit 2
fi

pre_status=$(git status --porcelain | sed '/^?? artifacts\/run\/NS-SYS-AGENT-050\//d')

run_and_check_disabled() {
  NS_RUNNER_ENABLED=0 "$BRIDGE" >/dev/null

  if ! rg -q "BRIDGE DISABLED" "$EVID_DIR/bridge.stdout"; then
    echo "FAIL: disabled stdout missing marker" >&2
    exit 1
  fi

  if [ "$(cat "$EVID_DIR/bridge.exitcode")" != "0" ]; then
    echo "FAIL: disabled exitcode not 0" >&2
    exit 1
  fi

  python3 - <<PY
import json
from pathlib import Path

meta = json.loads(Path("$EVID_DIR/bridge.meta.json").read_text(encoding="utf-8"))
if meta.get("enabled") is not False:
    raise SystemExit("enabled not false")
if meta.get("reason") != "DISABLED_BY_ENV":
    raise SystemExit("reason not DISABLED_BY_ENV")
PY
}

run_and_check_enabled() {
  NS_RUNNER_ENABLED=1 "$BRIDGE" bash -lc 'echo BRIDGE_ON_SMOKE' >/dev/null

  if ! rg -q "BRIDGE ENABLED" "$EVID_DIR/bridge.stdout"; then
    echo "FAIL: enabled stdout missing marker" >&2
    exit 1
  fi

  if [ "$(cat "$EVID_DIR/bridge.exitcode")" != "0" ]; then
    echo "FAIL: enabled exitcode not 0" >&2
    exit 1
  fi

  python3 - <<PY
import json
from pathlib import Path

meta = json.loads(Path("$EVID_DIR/bridge.meta.json").read_text(encoding="utf-8"))
if meta.get("enabled") is not True:
    raise SystemExit("enabled not true")
if meta.get("reason") != "ENABLED":
    raise SystemExit("reason not ENABLED")
PY
}

run_and_check_disabled
run_and_check_enabled

post_status=$(git status --porcelain | sed '/^?? artifacts\/run\/NS-SYS-AGENT-050\//d')
if [ "$pre_status" != "$post_status" ]; then
  echo "FAIL: workspace changed outside evidence scope" >&2
  exit 1
fi

echo "PASS"
