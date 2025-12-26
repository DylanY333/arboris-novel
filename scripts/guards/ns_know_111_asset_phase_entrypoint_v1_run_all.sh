#!/usr/bin/env bash
set -euo pipefail

ROOT="$(git rev-parse --show-toplevel)"
cd "$ROOT"

source scripts/gates/_lib_gate_v1.sh

TASK_ID="NS-KNOW-111-AssetPhase-EntryPoint-v1"
ENTRYPOINT="scripts/tools/asset_phase_entrypoint_v1.py"
ALLOWED_1="$ENTRYPOINT"
ALLOWED_2="scripts/guards/ns_know_111_asset_phase_entrypoint_v1_run_all.sh"
PACK="knowledge/decomp_template_pack_v1.json"

echo "=== ${TASK_ID} | RUN_ALL ==="
echo "root=$ROOT"

echo
echo "=== EVD-0 workspace status (porcelain) ==="
git status --porcelain || true

echo
echo "=== EVD-0 scope guard (tracked+untracked, file-level, ignore caches) ==="
scope_guard_allow_exact "$ALLOWED_1" "$ALLOWED_2" || exit 1

echo
echo "=== EVD-1 deps existence ==="
test -f "$PACK" || die "missing: $PACK"
test -x scripts/gates/_lib_gate_v1.sh || die "missing or non-executable: scripts/gates/_lib_gate_v1.sh"
python3 -V >/dev/null 2>&1 || die "python3 not available"
echo "OK: deps exist"

echo
echo "=== EVD-2 py_compile ==="
PYTHONPYCACHEPREFIX="/tmp/pycache_ns_know_111" python3 -m py_compile "$ENTRYPOINT"
echo "OK: py_compile"

echo
echo "=== EVD-3 smoke: load + list ==="
python3 - <<'PY'
from scripts.tools.asset_phase_entrypoint_v1 import load_pack, list_templates

obj = load_pack()
assert obj["source"] == "knowledge_hot_core"
assert "packs" in obj
for name in ("structure", "conflict", "character"):
    items = list_templates(name)
    assert isinstance(items, list)
print("OK: smoke")
PY

echo
echo "PASS"
exit 0
