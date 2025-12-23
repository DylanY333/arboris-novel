#!/usr/bin/env bash
set -euo pipefail
ROOT="$(git rev-parse --show-toplevel)"
cd "$ROOT"
source scripts/gates/_lib_gate_v1.sh

echo "=== PREFLIGHT: spec-only v1 ==="
echo "root=$ROOT"
echo
echo "=== CHECK: repo clean (recommended for spec-only) ==="
# spec-only should run on clean branch; enforce clean
require_clean_repo
echo "OK: repo clean"
echo "PASS"
exit 0
