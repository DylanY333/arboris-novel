#!/usr/bin/env bash
set -euo pipefail

echo "=== NS-PE-900-CanonicalPaths-v1 | RUN_ALL ==="
ROOT="$(git rev-parse --show-toplevel)"
echo "root=$ROOT"
cd "$ROOT"

DOC="docs/module_maps/module6_promptengine_canonical_paths_v1.md"

echo
echo "=== EVD-0 workspace status (porcelain) ==="
git status --porcelain

echo
echo "=== EVD-0 scope guard (ONLY these files may be changed) ==="
ALLOWED=(
  "docs/module_maps/module6_promptengine_canonical_paths_v1.md"
  "scripts/guards/ns_pe_900_canonicalpaths_v1_run_all.sh"
)
changed="$(git status --porcelain | awk '{print $2}' | sort -u)"
bad=()
while IFS= read -r f; do
  [[ -z "$f" ]] && continue
  ok=0
  for a in "${ALLOWED[@]}"; do
    [[ "$f" == "$a" ]] && ok=1
  done
  [[ $ok -eq 0 ]] && bad+=("$f")
done <<< "$changed"
if [[ ${#bad[@]} -ne 0 ]]; then
  echo "BAD: files outside scope detected:"
  printf "  - %s\n" "${bad[@]}"
  exit 1
fi
echo "OK: scope clean"

echo
echo "=== EVD-1 required tokens (must be present) ==="
test -f "$DOC" || { echo "FAIL: missing: $DOC"; exit 1; }

rg -n "^payload_v3$" "$DOC" >/dev/null
rg -n "^payload_v3\.template_context$" "$DOC" >/dev/null
rg -n "^payload_v3\.orchestrator_context$" "$DOC" >/dev/null
rg -n "^payload_v3\.evaluator_context$" "$DOC" >/dev/null

rg -n "^prompt_context_assemble$" "$DOC" >/dev/null
rg -n "^prompt_blocks_compose$" "$DOC" >/dev/null
rg -n "^final_prompt_render$" "$DOC" >/dev/null
rg -n "^llm_invoke$" "$DOC" >/dev/null

echo "OK: required tokens present"

echo
echo "PASS"
exit 0
