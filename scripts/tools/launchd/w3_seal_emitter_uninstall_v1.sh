#!/usr/bin/env bash
set -euo pipefail

LABEL="mswea.w3.seal.emitter.v1"
PLIST_DEST="${HOME}/Library/LaunchAgents/mswea.w3.seal.emitter.v1.plist"
USER_ID="$(id -u)"

launchctl bootout "gui/${USER_ID}/${LABEL}" >/dev/null 2>&1 || true
rm -f "${PLIST_DEST}"

echo "RESULT=PASS"
