#!/usr/bin/env bash
set -euo pipefail

MODE="${1:-}"
LINES="${2:-200}"
PLIST="${HOME}/Library/LaunchAgents/arboris.p0_autotest.plist"

if [[ ! -f "$PLIST" ]]; then
  echo "FAIL: plist not found: $PLIST"
  exit 1
fi

LOG_PATH="$(/usr/bin/python3 - <<'PY' "$PLIST"
from pathlib import Path
import plistlib
import sys

plist_path = Path(sys.argv[1])
data = plistlib.loads(plist_path.read_bytes())
log_path = data.get("StandardOutPath") or data.get("StandardErrorPath")
if not log_path:
    raise SystemExit("FAIL: no StandardOutPath/StandardErrorPath in plist")
print(log_path)
PY
)"

if [[ ! -f "$LOG_PATH" ]]; then
  echo "FAIL: log not found: $LOG_PATH"
  exit 1
fi

if [[ "$MODE" == "--latest" ]]; then
  /usr/bin/python3 - <<'PY' "$LOG_PATH"
from pathlib import Path
import sys

log_path = Path(sys.argv[1])
text = log_path.read_text()
marker = "=== NS-P0-AUTOTEST-v1 | RUN_ALL ==="
idx = text.rfind(marker)
if idx == -1:
    raise SystemExit("FAIL: marker not found in log")
print(text[idx:], end="")
PY
else
  tail -n "$LINES" "$LOG_PATH"
fi
