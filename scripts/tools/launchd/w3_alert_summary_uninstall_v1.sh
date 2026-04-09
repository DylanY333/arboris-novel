#!/usr/bin/env bash
set -euo pipefail

PLIST_DST="${HOME}/Library/LaunchAgents/mswea.w3.alert.summary.v1.plist"

launchctl bootout "gui/$(id -u)" "${PLIST_DST}" >/dev/null 2>&1 || true
rm -f "${PLIST_DST}"

echo "RESULT=PASS"
