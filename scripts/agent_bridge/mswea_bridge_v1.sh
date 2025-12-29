#!/usr/bin/env bash
set -euo pipefail

TASK_ID="NS-SYS-AGENT-050"
EVID_DIR="artifacts/run/${TASK_ID}"
STDOUT_FILE="${EVID_DIR}/bridge.stdout"
EXITCODE_FILE="${EVID_DIR}/bridge.exitcode"
META_FILE="${EVID_DIR}/bridge.meta.json"

mkdir -p "$EVID_DIR"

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

write_meta() {
  local enabled_value="$1"
  local reason="$2"
  local ts
  ts="$(date -u +"%Y-%m-%dT%H:%M:%SZ")"
  python3 - <<PY
import json
from pathlib import Path

enabled = "${enabled_value}".lower() == "true"
meta = {
    "task_id": "${TASK_ID}",
    "enabled": enabled,
    "timestamp": "${ts}",
    "reason": "${reason}",
}
Path("${META_FILE}").write_text(
    json.dumps(meta, indent=2, sort_keys=True) + "\n",
    encoding="utf-8",
)
PY
}

if [ "$enabled" = "false" ]; then
  msg="BRIDGE DISABLED (NS_RUNNER_ENABLED=0)"
  printf '%s\n' "$msg" | tee "$STDOUT_FILE" >/dev/null
  printf '0\n' > "$EXITCODE_FILE"
  write_meta "false" "DISABLED_BY_ENV"
  printf '%s\n' "$msg"
  exit 0
fi

msg="BRIDGE ENABLED (SMOKE MODE)"
cmd_exit=0
set +e
if [ "$#" -gt 0 ]; then
  {
    printf '%s\n' "$msg"
    "$@"
  } | tee "$STDOUT_FILE" >/dev/null
  cmd_exit=${PIPESTATUS[1]:-1}
else
  printf '%s\n' "$msg" | tee "$STDOUT_FILE" >/dev/null
  cmd_exit=0
fi
set -e

printf '%s\n' "$msg"
cat "$STDOUT_FILE" >/dev/null 2>&1 || true
printf '%s\n' "$cmd_exit" > "$EXITCODE_FILE"
write_meta "true" "ENABLED"

exit "$cmd_exit"
