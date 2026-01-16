#!/usr/bin/env bash
set -euo pipefail

TASK_ID="${TASK_ID:-}"
GUARD_COMMAND="${GUARD_COMMAND:-}"
ALLOWED_PREFIXES="${ALLOWED_PREFIXES:-}"
RETRY_BUDGET="${RETRY_BUDGET:-}"

BRIDGE="scripts/agent_bridge/mswea_bridge_v1.sh"

val="${NS_RUNNER_ENABLED:-0}"
val_lower="$(printf '%s' "$val" | tr '[:upper:]' '[:lower:]')"

enabled=false
case "$val_lower" in
  1|true|on|yes)
    enabled=true
    ;;
  *)
    enabled=false
    ;;
esac

if [ "$enabled" = "false" ]; then
  echo "RUNNER RETRY SKIPPED (bridge disabled)"
  exit 0
fi

if [ ! -x "$BRIDGE" ]; then
  echo "RUNNER RETRY SKIPPED (bridge missing)"
  exit 0
fi

if [ -z "$GUARD_COMMAND" ]; then
  GUARD_COMMAND="echo BRIDGE_ON_SMOKE"
fi

TASK_ID="$TASK_ID" \
GUARD_COMMAND="$GUARD_COMMAND" \
ALLOWED_PREFIXES="$ALLOWED_PREFIXES" \
RETRY_BUDGET="$RETRY_BUDGET" \
"$BRIDGE" bash -lc "$GUARD_COMMAND" >/dev/null 2>&1 || true

exit 0
