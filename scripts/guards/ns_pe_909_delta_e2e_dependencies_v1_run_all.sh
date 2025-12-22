#!/usr/bin/env bash
set -euo pipefail

echo "=== NS-PE-909-Delta-E2E-Dependencies-v1 | RUN_ALL ==="
ROOT="$(git rev-parse --show-toplevel)"
cd "$ROOT"
echo "root=$ROOT"

echo
echo "=== EVD-0 workspace status (porcelain) ==="
git status --porcelain

echo
echo "=== EVD-0 scope guard (ONLY these files may be changed) ==="
ALLOWED=(
  "openspec/specs/prompt_engine/pe_e2e_dependencies_v1.md"
  "scripts/guards/ns_pe_909_delta_e2e_dependencies_v1_run_all.sh"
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

echo "changed:"
if [[ -z "$changed" ]]; then
  echo "  (none)"
else
  echo "$changed" | sed 's/^/  - /'
fi

if [[ ${#bad[@]} -ne 0 ]]; then
  echo "BAD: files outside scope detected:"
  printf "  - %s\n" "${bad[@]}"
  exit 1
fi
echo "OK: scope clean"

echo
echo "=== EVD-1 required tokens (must be present) ==="
SSOT="openspec/specs/prompt_engine/pe_e2e_dependencies_v1.md"
test -f "$SSOT" || { echo "FAIL: missing SSOT: $SSOT"; exit 1; }

rg -n "^LLM_INVOKE_MODE:\s*SNAPSHOT_ONLY$" "$SSOT" >/dev/null || {
  echo "FAIL: missing token: LLM_INVOKE_MODE: SNAPSHOT_ONLY"
  exit 1
}
rg -n "^EVAL_PREVIEW_MODE:\s*SNAPSHOT_EVALUATOR_CONTEXT_ONLY$" "$SSOT" >/dev/null || {
  echo "FAIL: missing token: EVAL_PREVIEW_MODE: SNAPSHOT_EVALUATOR_CONTEXT_ONLY"
  exit 1
}
echo "OK: required tokens present"

echo
echo "=== EVD-2 forbidden tokens (must be 0 hits) ==="
# Ban anything that implies invocation/retry/multicall/writeback/schema expansion.
FORBIDDEN='(invoke|retry|multi[-_ ]?call|writeback|mutate|schema|metadata\.)'
if rg -n "$FORBIDDEN" "$SSOT"; then
  echo "FAIL: forbidden tokens found"
  exit 1
fi
echo "OK: forbidden tokens 0 hits"

echo
echo "PASS"
exit 0
