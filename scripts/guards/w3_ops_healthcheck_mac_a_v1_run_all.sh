#!/usr/bin/env bash
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"

if git -C "$REPO_ROOT" status --porcelain | rg -n ".+" >/dev/null 2>&1; then
  echo "RESULT=FAIL reason=repo_dirty_before"
  exit 1
fi

bash "$REPO_ROOT/scripts/tools/w3_ops_healthcheck_mac_a_v1.sh"

if git -C "$REPO_ROOT" status --porcelain | rg -n ".+" >/dev/null 2>&1; then
  echo "RESULT=FAIL reason=repo_dirty_after"
  exit 1
fi

exit 0
