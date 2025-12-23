#!/usr/bin/env bash
set -euo pipefail

usage() {
  echo "usage: $0 <EVIDENCE_SCRIPT_PATH> [TASK_ID] [TASK_TITLE]"
}

if [[ $# -lt 1 ]]; then
  usage
  exit 2
fi

EVIDENCE_SCRIPT="$1"
TASK_ID="${2:-}"
TASK_TITLE="${3:-}"

ROOT="$(git rev-parse --show-toplevel)"
cd "$ROOT"

if [[ ! -f "$EVIDENCE_SCRIPT" ]]; then
  echo "FAIL: evidence script not found: $EVIDENCE_SCRIPT"
  exit 2
fi

if [[ ! -x "$EVIDENCE_SCRIPT" ]]; then
  echo "FAIL: evidence script not executable: $EVIDENCE_SCRIPT"
  echo "hint: chmod +x \"$EVIDENCE_SCRIPT\""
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
