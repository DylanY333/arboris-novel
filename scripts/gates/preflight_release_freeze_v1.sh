#!/usr/bin/env bash
set -euo pipefail
ROOT="$(git rev-parse --show-toplevel)"
cd "$ROOT"
source scripts/gates/_lib_gate_v1.sh

echo "=== PREFLIGHT: release/freeze v1 ==="
echo "root=$ROOT"
echo
echo "=== CHECK: repo clean ==="
require_clean_repo
echo "OK: repo clean"
echo
echo "=== CHECK: freeze_task exists ==="
test -x scripts/release/freeze_task.sh || die "missing or non-executable: scripts/release/freeze_task.sh"
echo "OK: scripts/release/freeze_task.sh"
echo "PASS"
exit 0
