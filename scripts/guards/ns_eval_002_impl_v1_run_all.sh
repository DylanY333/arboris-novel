#!/usr/bin/env bash
set -euo pipefail

echo "=== NS-EVAL-002-Impl-v1 | RUN_ALL (script-only evidence) ==="

ROOT="$(git rev-parse --show-toplevel)"
cd "$ROOT"

echo
echo "=== EVD-0 repo root ==="
echo "root=$ROOT"

echo
echo "=== EVD-0 workspace status ==="
git status --porcelain || true

echo
echo "=== EVD-0 scope guard (ONLY these files may be modified for impl commit) ==="
# NOTE: This script itself is NOT part of the impl scope; it is governance/evidence infra.
# It only reports. Reviewer can use it for evidence, but your impl commit should remain scoped.
allowed_impl=(
  "backend/app/services/evaluator/pattern_fit_scorer_v1.py"
  "backend/tests/evaluator/test_pattern_fit_scorer_v1.py"
)
changed="$(git diff --name-only || true)"
bad=()
if [[ -n "$changed" ]]; then
  while IFS= read -r f; do
    [[ -z "$f" ]] && continue
    ok=0
    for a in "${allowed_impl[@]}"; do
      [[ "$f" == "$a" ]] && ok=1
    done
    [[ $ok -eq 0 ]] && bad+=("$f")
  done <<< "$changed"
fi
echo "changed:"
if [[ -n "$changed" ]]; then
  printf "  - %s\n" $changed
else
  echo "  (none)"
fi
if [[ ${#bad[@]} -ne 0 ]]; then
  echo "BAD: files outside impl scope detected:"
  printf "  - %s\n" "${bad[@]}"
  exit 1
fi
echo "OK: impl scope clean"

echo
echo "=== EVD-1 SSOT existence (weights/inputs/outputs) ==="
for p in \
  "openspec/specs/eval/pattern_fit_scorer_inputs_v1.md" \
  "openspec/specs/eval/pattern_fit_scorer_outputs_v1.md" \
  "openspec/specs/eval/pattern_fit_scorer_weights_v1.md"
do
  if [[ ! -f "$p" ]]; then
    echo "FAIL: missing SSOT file: $p"
    exit 1
  fi
  echo "OK: exists: $p"
done

echo
echo "=== EVD-1a SSOT tokens (rg must hit) ==="
rg -n "^(template_features|merged_context)$" openspec/specs/eval/pattern_fit_scorer_inputs_v1.md >/dev/null
echo "OK: inputs tokens hit"

rg -n "^(fit_score|matched_features|missing_features|rationale)$" openspec/specs/eval/pattern_fit_scorer_outputs_v1.md >/dev/null
echo "OK: outputs tokens hit"

rg -n "match_ratio_weight:\s*1\.0" openspec/specs/eval/pattern_fit_scorer_weights_v1.md >/dev/null
echo "OK: weights token hit"

echo
echo "=== EVD-2 full repo gate (coverage >=85) ==="
pytest -q backend/tests

echo
echo "=== DONE ==="
