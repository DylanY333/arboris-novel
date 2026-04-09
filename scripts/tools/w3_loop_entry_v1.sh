#!/bin/bash
set -euo pipefail

# W3 Loop Entry v1: hard preflight gate before any Codex/loop work
REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$REPO_ROOT"

# Mandatory env lock (override allowed)
export CODEX_HOME="${CODEX_HOME:-/Users/dylanyeh/.cache/mswea/codex_home_auth}"
export CODEX_BIN="${CODEX_BIN:-/Users/dylanyeh/.nvm/versions/node/v22.16.0/bin/codex}"
PATH_BASE="/usr/bin:/bin:/usr/sbin:/sbin:$(dirname "$CODEX_BIN")"
if [ -d "/opt/homebrew/bin" ]; then
  PATH_BASE="${PATH_BASE}:/opt/homebrew/bin"
fi
if [ -d "/usr/local/bin" ]; then
  PATH_BASE="${PATH_BASE}:/usr/local/bin"
fi
export PATH="${PATH_BASE}"
export NODE_OPTIONS="${NODE_OPTIONS:---dns-result-order=ipv4first}"

echo "W3_LOOP_ENTRY=BEGIN"
echo "W3_LOOP_ENTRY_CODEX_HOME=$CODEX_HOME"
echo "W3_LOOP_ENTRY_CODEX_BIN=$CODEX_BIN"

# Hard gate (fail-closed)
bash scripts/guards/w3_preflight_gate_v1.sh

echo "W3_LOOP_ENTRY=GATE_PASS"

# Dispatch to the real loop command passed as args
# Example:
#   scripts/tools/w3_loop_entry_v1.sh python3 scripts/tools/w3_loop_daemon.py --drain
if [ "$#" -lt 1 ]; then
  echo "W3_LOOP_ENTRY_FAIL_REASON=missing_command"
  exit 64
fi

exec "$@"
