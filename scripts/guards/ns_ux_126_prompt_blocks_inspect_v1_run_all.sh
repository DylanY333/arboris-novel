#!/usr/bin/env bash
set -euo pipefail

ROOT="$(git rev-parse --show-toplevel)"
cd "$ROOT"

source scripts/gates/_lib_gate_v1.sh

TASK_ID="NS-UX-126-WritingDesk-PromptBlocks-Inspect-v1"
SRC="backend/app/services/writingdesk/prompt_blocks_inspect_v1.py"
TEST="backend/tests/writingdesk/test_prompt_blocks_inspect_v1.py"
GUARD="scripts/guards/ns_ux_126_prompt_blocks_inspect_v1_run_all.sh"

ALLOWED_1="$SRC"
ALLOWED_2="$TEST"
ALLOWED_3="$GUARD"

DEPS="docs/module_maps/module12_writingdesk_reconciliation_v1.md"
FULL_LOOP="backend/app/services/prompt_engine/e2e_full_loop_v1.py"

PYTEST_CMD="pytest -q -o addopts= backend/tests/writingdesk/test_prompt_blocks_inspect_v1.py"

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
test -f "$DEPS" || die "missing: $DEPS"
test -f "$FULL_LOOP" || die "missing: $FULL_LOOP"
python3 -V >/dev/null 2>&1 || die "python3 not available"
echo "OK: deps exist"

echo
echo "=== EVD-2 py_compile ==="
PYTHONPYCACHEPREFIX="/tmp/pycache_ns_ux_126" python3 -m py_compile "$SRC"
echo "OK: py_compile"

echo
echo "=== EVD-3 pytest ==="
PYTHONPYCACHEPREFIX="/tmp/pycache_ns_ux_126" $PYTEST_CMD
echo "OK: pytest"

echo
echo "PASS"
exit 0
