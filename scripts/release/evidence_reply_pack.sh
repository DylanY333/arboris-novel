#!/usr/bin/env bash
set -euo pipefail

# args:
# - freeze_task.sh calls guards with 0 args; we default to router v2.
# - normal usage is 3 args: <EVIDENCE_SCRIPT> <TASK_ID> <TASK_TITLE>
if [[ $# -lt 1 ]]; then
  EVIDENCE_SCRIPT="scripts/gates/route_from_review_v2.sh"
  TASK_ID="UNSPECIFIED"
  TASK_TITLE="unspecified"
elif [[ $# -eq 1 ]]; then
  EVIDENCE_SCRIPT="$1"
  TASK_ID="UNSPECIFIED"
  TASK_TITLE="unspecified"
else
  EVIDENCE_SCRIPT="$1"
  TASK_ID="${2:-UNSPECIFIED}"
  TASK_TITLE="${3:-unspecified}"
fi

ROOT="$(git rev-parse --show-toplevel)"
cd "$ROOT"

if [[ ! -f "$EVIDENCE_SCRIPT" ]]; then
  echo "FAIL: evidence script not found: $EVIDENCE_SCRIPT" >&2
  exit 2
fi
if [[ ! -x "$EVIDENCE_SCRIPT" ]]; then
  echo "FAIL: evidence script not executable: $EVIDENCE_SCRIPT" >&2
  echo "hint: chmod +x \"$EVIDENCE_SCRIPT\"" >&2
  exit 2
fi

echo "[TaskID: ${TASK_ID}] ${TASK_TITLE}"
echo
echo "=== Evidence (Script-Only) ==="
echo "${EVIDENCE_SCRIPT}"
echo
echo "=== Script Stdout (verbatim) ==="
echo '```bash'
echo 'cd "$(git rev-parse --show-toplevel)"'
echo "bash \"${EVIDENCE_SCRIPT}\"; echo \"exit=\$?\""

set +e
bash "${EVIDENCE_SCRIPT}"
code=$?
echo "exit=${code}"
set -e

echo '```'
exit "${code}"
