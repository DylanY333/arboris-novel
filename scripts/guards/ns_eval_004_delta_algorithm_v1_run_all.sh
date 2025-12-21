#!/usr/bin/env bash
set -euo pipefail
echo "=== NS-EVAL-004-Delta-Algorithm-v1 | RUN_ALL ==="
ROOT="$(git rev-parse --show-toplevel)"
echo "root=$ROOT"
cd "$ROOT"

echo
echo "=== EVD-0 workspace status (porcelain) ==="
git status --porcelain

echo
echo "=== EVD-0 scope guard (ONLY these files may be modified) ==="
ALLOWED=(
  "openspec/specs/eval/scene_quality_predictor_algorithm_v1.md"
  "scripts/guards/ns_eval_004_delta_algorithm_v1_run_all.sh"
)
changed="$(git status --porcelain | awk '{print $2}' | sort -u)"
bad=()
while IFS= read -r f; do
  [[ -z "$f" ]] && continue
  ok=0
  for a in "${ALLOWED[@]}"; do [[ "$f" == "$a" ]] && ok=1; done
  [[ $ok -eq 0 ]] && bad+=("$f")
done <<< "$changed"
if [[ ${#bad[@]} -ne 0 ]]; then
  echo "BAD: files outside scope detected:"
  printf "  - %s\n" "${bad[@]}"
  exit 1
fi
echo "OK: scope clean"

SPEC="openspec/specs/eval/scene_quality_predictor_algorithm_v1.md"
echo
echo "=== EVD-1 required file exists ==="
[[ -f "$SPEC" ]] && echo "OK: exists: $SPEC" || { echo "FAIL: missing: $SPEC"; exit 1; }

echo
echo "=== EVD-2 required sections ==="
rg -n "^## (INPUT_BINDINGS|OUTPUT_FORMULAS|WEIGHT_MAP|MISSING_INPUT_POLICY)$" "$SPEC" >/dev/null || {
  echo "FAIL: missing required sections"
  exit 1
}
echo "OK: required sections present"

echo
echo "=== EVD-3 forbidden tokens (must be 0 hits) ==="
FORBIDDEN='(penalt|trigger|deduct|severity|threshold|llm|model|compute|python)'
if rg -n "$FORBIDDEN" "$SPEC"; then
  echo "FAIL: forbidden tokens found"
  exit 1
fi
echo "OK: forbidden tokens 0 hits"

echo
echo "PASS"
exit 0
