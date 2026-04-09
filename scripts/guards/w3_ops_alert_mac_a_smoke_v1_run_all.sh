#!/usr/bin/env bash
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
EMITTER="$REPO_ROOT/scripts/tools/w3_ops_alert_emitter_mac_a_v1.py"
ALERT_ROOT="$REPO_ROOT/artifacts/w3_alerts/mac_a"

if git -C "$REPO_ROOT" status --porcelain | rg -n ".+" >/dev/null 2>&1; then
  echo "RESULT=FAIL reason=repo_dirty_before"
  exit 1
fi

mkdir -p "$ALERT_ROOT"

pass_input=$(cat <<'EOF'
ROUND_START=2026-02-04T00:00:00Z
MODE=auto
PULLER_RESULT=PASS PULL_TASKS_FOUND=0
GENERATOR_RESULT=PASS L2B_CREATED=0
CONFIRM_EXECUTION=no CODEX_RUNS=0 SKIP_REASON=needs_human_confirm
L3_RESULT=PASS L3_COMMITS=0
L4_RESULT=PASS L4_WRITEBACKS_OK=0
DRIVE_SENDER_RESULT=NOOP
ROUND_END=2026-02-04T00:00:10Z
RESULT=PASS
EOF
)

fail_input=$(cat <<'EOF'
ROUND_START=2026-02-04T00:10:00Z
MODE=auto
PULLER_RESULT=FAIL PULL_TASKS_FOUND=0
GENERATOR_RESULT=PASS L2B_CREATED=0
L3_RESULT=PASS L3_COMMITS=0
L4_RESULT=PASS L4_WRITEBACKS_OK=0
DRIVE_SENDER_RESULT=FAIL
DRIVE_DELIVERY_OK=false
ssh: connect to host 100.113.180.76 port 22: Operation not permitted
ROUND_END=2026-02-04T00:10:10Z
RESULT=PASS
EOF
)

printf "%s\n" "$pass_input" | python3 "$EMITTER"
PASS_DIR="$(ls -dt "$ALERT_ROOT"/* | head -n 1)"
python3 - <<PY
import json,sys
p = "$PASS_DIR/alert.json"
with open(p, "r", encoding="utf-8") as f:
    data = json.load(f)
if data.get("overall") != "OK":
    print("RESULT=FAIL reason=pass_overall_not_ok")
    sys.exit(1)
PY

sleep 1

printf "%s\n" "$fail_input" | python3 "$EMITTER"
FAIL_DIR="$(ls -dt "$ALERT_ROOT"/* | head -n 1)"
python3 - <<PY
import json,sys
p = "$FAIL_DIR/alert.json"
with open(p, "r", encoding="utf-8") as f:
    data = json.load(f)
if data.get("overall") != "DEGRADED":
    print("RESULT=FAIL reason=fail_overall_not_degraded")
    sys.exit(1)
if not data.get("reasons"):
    print("RESULT=FAIL reason=reasons_empty")
    sys.exit(1)
PY

echo "RESULT=PASS"

if git -C "$REPO_ROOT" status --porcelain | rg -n ".+" >/dev/null 2>&1; then
  echo "RESULT=FAIL reason=repo_dirty_after"
  exit 1
fi

exit 0
