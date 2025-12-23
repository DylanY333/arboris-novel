#!/usr/bin/env bash
set -euo pipefail
ROOT="$(git rev-parse --show-toplevel)"
cd "$ROOT"
source scripts/gates/_lib_gate_v1.sh

echo "=== GUARD_TEMPLATE v1 ==="
echo "root=$ROOT"
echo
echo "=== EVD-0 workspace status (porcelain) ==="
git status --porcelain

echo
echo "=== EVD-0 scope guard (tracked+untracked, file-level, ignore caches) ==="
# Fill ALLOWED with exact file paths in the guard that copies this template.
ALLOWED=()
scope_guard_allow_exact "${ALLOWED[@]}"

echo
echo "PASS"
exit 0
