#!/usr/bin/env bash
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
INSTALL="$REPO_ROOT/scripts/tools/launchd/w3_alert_summary_install_v1.sh"
UNINSTALL="$REPO_ROOT/scripts/tools/launchd/w3_alert_summary_uninstall_v1.sh"
SUMMARY_LATEST="$REPO_ROOT/artifacts/w3_alerts/summary/latest.json"

if git -C "$REPO_ROOT" status --porcelain | rg -n ".+" >/dev/null 2>&1; then
  echo "RESULT=FAIL reason=repo_dirty_before"
  exit 1
fi

bash "$INSTALL"

PREV_MTIME=0
if [ -f "$SUMMARY_LATEST" ]; then
  PREV_MTIME="$(stat -f %m "$SUMMARY_LATEST" 2>/dev/null || echo 0)"
fi

FOUND_UPDATED="false"
for _ in 1 2 3 4; do
  sleep 5
  if [ -f "$SUMMARY_LATEST" ]; then
    CUR_MTIME="$(stat -f %m "$SUMMARY_LATEST" 2>/dev/null || echo 0)"
    if [ "$PREV_MTIME" -eq 0 ] || [ "$CUR_MTIME" -gt "$PREV_MTIME" ]; then
      if python3 - <<PY
import json,sys
from pathlib import Path
p = Path("$SUMMARY_LATEST")
try:
    json.loads(p.read_text(encoding="utf-8"))
except Exception:
    sys.exit(1)
PY
      then
        FOUND_UPDATED="true"
        break
      fi
    fi
  fi
done

if [ "$FOUND_UPDATED" != "true" ]; then
  echo "RESULT=FAIL reason=latest_not_updated"
  bash "$UNINSTALL" || true
  exit 1
fi

launchctl print "gui/$(id -u)/mswea.w3.alert.summary.v1" | head -n 40

bash "$UNINSTALL"

echo "RESULT=PASS"

if git -C "$REPO_ROOT" status --porcelain | rg -n ".+" >/dev/null 2>&1; then
  echo "RESULT=FAIL reason=repo_dirty_after"
  exit 1
fi

exit 0
