#!/usr/bin/env bash
set -euo pipefail

if [[ $# -lt 2 ]]; then
  echo "usage: $0 <TASK_ID> <GUARD_SCRIPT_PATH> [TITLE]" >&2
  exit 2
fi

TASK_ID="$1"
GUARD="$2"
TITLE="${3:-}"

ROOT="$(git rev-parse --show-toplevel)"

if [[ ! -f "$GUARD" ]]; then
  echo "FAIL: guard not found: $GUARD" >&2
  exit 2
fi
if [[ ! -x "$GUARD" ]]; then
  echo "FAIL: guard not executable: $GUARD" >&2
  exit 2
fi

echo "[TaskID: ${TASK_ID}] ${TITLE}"
echo
echo "=== Evidence (Script-Only) ==="
echo "${GUARD}"
echo
echo "=== Script Stdout (verbatim) ==="
echo '```bash'
echo "cd \"${ROOT}\""
echo "bash \"${GUARD}\"; echo \"exit=\$?\""
set +e
( cd "${ROOT}" && bash "${GUARD}"; echo "exit=$?" )
gexit=$?
set -e
echo '```'
echo
echo "=== Router (verbatim) ==="
echo '```text'
set +e
( cd "${ROOT}" && bash scripts/gates/route_from_review_v2.sh )
rexit=$?
set -e
echo "router_exit=${rexit}"
echo '```'

# Exit with guard status so CI/automation can key off it
exit "${gexit}"
