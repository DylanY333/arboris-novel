#!/usr/bin/env bash
set -euo pipefail
ROOT="$(git rev-parse --show-toplevel)"
cd "$ROOT"
source scripts/gates/_lib_gate_v1.sh

echo "=== PREFLIGHT: impl v1 ==="
echo "root=$ROOT"
echo
echo "=== CHECK: repo clean ==="
require_clean_repo
echo "OK: repo clean"
echo
echo "=== CHECK: python + rg available ==="
python -V >/dev/null 2>&1 || die "python not available"
rg --version >/dev/null 2>&1 || die "rg not available"
echo "OK: tools present"
echo "PASS"
exit 0
