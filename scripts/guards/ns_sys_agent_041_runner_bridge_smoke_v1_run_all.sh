#!/usr/bin/env bash
set -euo pipefail

ROOT="$(git rev-parse --show-toplevel)"
cd "$ROOT"

DISPATCH="scripts/runner/runner_retry_dispatch_v1.sh"
BRIDGE_EVID_DIR="artifacts/run/NS-SYS-AGENT-050"

if [ ! -x "$DISPATCH" ]; then
  echo "FAIL: missing dispatch: $DISPATCH" >&2
  exit 2
fi

run_off() {
  output=$(NS_RUNNER_ENABLED=0 \
    TASK_ID=NS-SYS-AGENT-041 \
    GUARD_COMMAND="echo OFF_PATH" \
    ALLOWED_PREFIXES="scripts" \
    RETRY_BUDGET=1 \
    "$DISPATCH")

  if ! printf '%s' "$output" | rg -q "RUNNER RETRY SKIPPED"; then
    echo "FAIL: OFF path missing skip marker" >&2
    exit 1
  fi
}

run_on() {
  NS_RUNNER_ENABLED=1 \
    TASK_ID=NS-SYS-AGENT-041 \
    GUARD_COMMAND="echo BRIDGE_ON_SMOKE" \
    ALLOWED_PREFIXES="scripts" \
    RETRY_BUDGET=1 \
    "$DISPATCH" >/dev/null

  for file in bridge.stdout bridge.exitcode bridge.meta.json; do
    if [ ! -s "$BRIDGE_EVID_DIR/$file" ]; then
      echo "FAIL: missing bridge evidence $file" >&2
      exit 1
    fi
  done
}

run_off
run_on

echo "PASS"
