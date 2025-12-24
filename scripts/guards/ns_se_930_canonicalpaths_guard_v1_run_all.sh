#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$ROOT_DIR"

TASK_ID="NS-SE-930-Delta-CanonicalPaths+Guard-v1"

ALLOWED_1="docs/module_maps/module4_storyengine_canonical_paths_v1.md"
ALLOWED_2="scripts/guards/ns_se_930_canonicalpaths_guard_v1_run_all.sh"

fail() {
  echo "FAIL: $*" >&2
  exit 1
}

ignored_path() {
  case "$1" in
    */.DS_Store|.DS_Store) return 0 ;;
    */__pycache__/*|*/__pycache__|__pycache__) return 0 ;;
    */.pytest_cache/*|*/.pytest_cache|.pytest_cache) return 0 ;;
    */.mypy_cache/*|*/.mypy_cache|.mypy_cache) return 0 ;;
    */.ruff_cache/*|*/.ruff_cache|.ruff_cache) return 0 ;;
    */.cache/*|*/.cache|.cache) return 0 ;;
    */.idea/*|*/.idea|.idea) return 0 ;;
    */.vscode/*|*/.vscode|.vscode) return 0 ;;
    */node_modules/*|*/node_modules|node_modules) return 0 ;;
    */.venv/*|*/.venv|.venv) return 0 ;;
    */venv/*|*/venv|venv) return 0 ;;
    */dist/*|*/dist|dist) return 0 ;;
    */build/*|*/build|build) return 0 ;;
    */artifacts/*|*/artifacts|artifacts) return 0 ;;
    */_git_reclone/*|*/_git_reclone|_git_reclone) return 0 ;;
    *.pyc) return 0 ;;
    *) return 1 ;;
  esac
}

printf "=== %s | RUN_ALL ===\n" "$TASK_ID"
echo "repo_root=${ROOT_DIR}"

echo
echo "=== workspace status (porcelain) ==="
git status --porcelain=v1 -uall || true

echo
echo "=== scope guard (tracked + untracked) ==="
STATUS_LINES="$(git status --porcelain=v1 -uall || true)"
if [[ -n "${STATUS_LINES}" ]]; then
  while IFS= read -r line; do
    [[ -z "$line" ]] && continue
    rest="${line:3}"
    if [[ "$rest" == *" -> "* ]]; then
      path="${rest##* -> }"
    else
      path="$rest"
    fi
    if ignored_path "$path"; then
      continue
    fi
    if [[ "$path" != "$ALLOWED_1" && "$path" != "$ALLOWED_2" ]]; then
      fail "out-of-scope change detected: ${path}"
    fi
  done <<< "${STATUS_LINES}"
fi
echo "OK: scope clean"

echo
echo "=== required token hits ==="
rg -n "payload_v3.orchestrator_context" "$ALLOWED_1" >/dev/null || fail "missing token: payload_v3.orchestrator_context"
rg -n "payload_v3.template_context" "$ALLOWED_1" >/dev/null || fail "missing token: payload_v3.template_context"
rg -n "payload_v3.worldbook_context" "$ALLOWED_1" >/dev/null || fail "missing token: payload_v3.worldbook_context"
rg -n "payload_v3.character_context" "$ALLOWED_1" >/dev/null || fail "missing token: payload_v3.character_context"

rg -n "assemble_story_context" "$ALLOWED_1" >/dev/null || fail "missing token: assemble_story_context"
rg -n "apply_story_workflow" "$ALLOWED_1" >/dev/null || fail "missing token: apply_story_workflow"
rg -n "render_story_output" "$ALLOWED_1" >/dev/null || fail "missing token: render_story_output"

rg -n "generation_result" "$ALLOWED_1" >/dev/null || fail "missing token: generation_result"
rg -n "story_trace" "$ALLOWED_1" >/dev/null || fail "missing token: story_trace"
rg -n "revision_context" "$ALLOWED_1" >/dev/null || fail "missing token: revision_context"

echo "OK: required tokens present"

echo
echo "=== red lines present (verbatim) ==="
rg -n "StoryEngine MUST NOT invoke Orchestrator" "$ALLOWED_1" >/dev/null || fail "missing red line: invoke Orchestrator"
rg -n "StoryEngine MUST NOT invoke Evaluator" "$ALLOWED_1" >/dev/null || fail "missing red line: invoke Evaluator"
rg -n "StoryEngine MUST NOT write back to payload_v3" "$ALLOWED_1" >/dev/null || fail "missing red line: write back to payload_v3"
rg -n "StoryEngine MUST NOT bypass canonical workflow" "$ALLOWED_1" >/dev/null || fail "missing red line: bypass canonical workflow"
rg -n "StoryEngine MUST NOT introduce non-deterministic branches" "$ALLOWED_1" >/dev/null || fail "missing red line: non-deterministic branches"

echo "OK: red lines enforced"

echo
echo "PASS"
exit 0
