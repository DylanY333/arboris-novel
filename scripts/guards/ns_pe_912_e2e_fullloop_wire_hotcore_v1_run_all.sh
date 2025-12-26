#!/usr/bin/env bash
set -euo pipefail

ROOT="$(git rev-parse --show-toplevel)"
cd "$ROOT"

source scripts/gates/_lib_gate_v1.sh

TASK_ID="NS-PE-912-E2E-FullLoop-HotCore-Wire-v1"
SRC="backend/app/services/prompt_engine/e2e_full_loop_v1.py"
TEST="backend/tests/prompt_engine/test_e2e_full_loop_v1.py"
GUARD="scripts/guards/ns_pe_912_e2e_fullloop_wire_hotcore_v1_run_all.sh"

ALLOWED_1="$SRC"
ALLOWED_2="$TEST"
ALLOWED_3="$GUARD"

HOT_CORE_INDEX="knowledge_hot_core/knowledge_index.json"
ORCH="backend/app/services/prompt_engine/prompt_orchestrator_hotcore_v1.py"
CANON="docs/module_maps/module6_promptengine_canonical_paths_v1.md"
DEPS="openspec/specs/prompt_engine/pe_e2e_dependencies_v1.md"

PYTEST_CMD="pytest -q -o addopts= backend/tests/prompt_engine/test_e2e_full_loop_v1.py"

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
test -f "$HOT_CORE_INDEX" || die "missing: $HOT_CORE_INDEX"
test -f "$ORCH" || die "missing: $ORCH"
test -f "$CANON" || die "missing: $CANON"
test -f "$DEPS" || die "missing: $DEPS"
rg -n "LLM_INVOKE_MODE:\s*SNAPSHOT_ONLY" "$DEPS" >/dev/null
python3 -V >/dev/null 2>&1 || die "python3 not available"
echo "OK: deps exist"

echo
echo "=== EVD-2 py_compile ==="
PYTHONPYCACHEPREFIX="/tmp/pycache_ns_pe_912" python3 -m py_compile "$SRC"
echo "OK: py_compile"

echo
echo "=== EVD-3 pytest ==="
PYTHONPYCACHEPREFIX="/tmp/pycache_ns_pe_912" $PYTEST_CMD
echo "OK: pytest"

echo
echo "PASS"
exit 0
