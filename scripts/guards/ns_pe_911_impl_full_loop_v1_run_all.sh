#!/usr/bin/env bash
set -euo pipefail

ROOT="$(git rev-parse --show-toplevel)"
cd "$ROOT"

source scripts/gates/_lib_gate_v1.sh

TASK_ID="NS-PE-911-Impl-FullLoop-v1"
SRC="backend/app/services/prompt_engine/full_loop_v1.py"
TEST="backend/tests/prompt_engine/test_full_loop_v1.py"
GUARD="scripts/guards/ns_pe_911_impl_full_loop_v1_run_all.sh"

ALLOWED_1="$SRC"
ALLOWED_2="$TEST"
ALLOWED_3="$GUARD"

DEP_909="openspec/specs/prompt_engine/pe_e2e_dependencies_v1.md"
DEP_910="backend/app/services/prompt_engine/e2e_render_snapshot_v1.py"
DEP_ORCH="backend/app/services/prompt_engine/prompt_orchestrator_hotcore_v1.py"
P0_AUTOTEST="scripts/guards/ns_p0_autotest_v1_run_all.sh"

PYTEST_CMD="pytest -q -o addopts= backend/tests/prompt_engine/test_full_loop_v1.py"

echo "=== ${TASK_ID} | RUN_ALL ==="
echo "root=$ROOT"

echo
echo "=== EVD-0 workspace status (porcelain) ==="
git status --porcelain || true

echo
echo "=== EVD-0 scope guard (tracked+untracked, file-level, ignore caches) ==="
scope_guard_allow_exact "$ALLOWED_1" "$ALLOWED_2" "$ALLOWED_3" || exit 1

echo
echo "=== EVD-1 deps existence ==="
test -f "$DEP_909" || die "missing: $DEP_909"
test -f "$DEP_910" || die "missing: $DEP_910"
test -f "$DEP_ORCH" || die "missing: $DEP_ORCH"
python3 -V >/dev/null 2>&1 || die "python3 not available"
echo "OK: deps exist"

echo
echo "=== EVD-2 py_compile ==="
PYTHONPYCACHEPREFIX="/tmp/pycache_ns_pe_911" python3 -m py_compile "$SRC"
echo "OK: py_compile"

echo
echo "=== EVD-3 pytest ==="
PYTHONPYCACHEPREFIX="/tmp/pycache_ns_pe_911" $PYTEST_CMD
echo "OK: pytest"

echo
echo "=== EVD-4 P0 autotest hook ==="
bash "$P0_AUTOTEST"

echo
echo "PASS"
exit 0
