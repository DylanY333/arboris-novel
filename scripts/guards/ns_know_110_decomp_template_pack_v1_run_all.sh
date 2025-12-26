#!/usr/bin/env bash
set -euo pipefail

ROOT="$(git rev-parse --show-toplevel)"
cd "$ROOT"

source scripts/gates/_lib_gate_v1.sh

TASK_ID="NS-KNOW-110-DecompTemplatePack-v1"
GEN="scripts/tools/build_decomp_template_pack_v1.py"
OUT="knowledge/decomp_template_pack_v1.json"
ALLOWED_1="$GEN"
ALLOWED_2="$OUT"
ALLOWED_3="scripts/guards/ns_know_110_decomp_template_pack_v1_run_all.sh"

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
test -d knowledge_hot_core || die "missing: knowledge_hot_core/"
test -x scripts/gates/_lib_gate_v1.sh || die "missing or non-executable: scripts/gates/_lib_gate_v1.sh"
python3 -V >/dev/null 2>&1 || die "python3 not available"
echo "OK: deps exist"

echo
echo "=== EVD-2 generate (run 1) ==="
python3 "$GEN"
test -f "$OUT" || die "missing output: $OUT"
cp -f "$OUT" "${OUT}.run1"

echo
echo "=== EVD-3 json schema checks ==="
python3 - <<'PY'
import json, sys
p="knowledge/decomp_template_pack_v1.json"
obj=json.load(open(p,"r",encoding="utf-8"))
req_top={"version","source","generated_utc","packs"}
assert set(obj.keys())==req_top, f"top keys mismatch: {set(obj.keys())}"
assert obj["version"]=="v1"
assert obj["source"]=="knowledge_hot_core"
packs=obj["packs"]
assert set(packs.keys())=={"structure","conflict","character"}
for k,v in packs.items():
    assert isinstance(v,list)
    assert len(v) <= 8
    for item in v:
        need={"template_id","pack","entry_id","title","prompt_text","pattern_features","writing_moves","guardrails","source_refs"}
        assert set(item.keys())==need, (k, set(item.keys()))
        assert item["pack"]==k
        assert item["template_id"]==f"decomp_{k}_{item['entry_id']}"
        assert isinstance(item["pattern_features"], list)
        assert isinstance(item["writing_moves"], list)
        assert isinstance(item["guardrails"], list)
        assert isinstance(item["source_refs"], list)
        assert isinstance(item["prompt_text"], str)
print("OK: schema checks")
PY

echo
echo "=== EVD-4 deterministic check (run 2, byte-identical) ==="
python3 "$GEN"
cmp -s "$OUT" "${OUT}.run1" || die "non-deterministic output (files differ)"
echo "OK: byte-identical"
rm -f "${OUT}.run1"

echo
echo "PASS"
exit 0
