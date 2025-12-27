#!/usr/bin/env bash
set -euo pipefail

ROOT="$(git rev-parse --show-toplevel)"
cd "$ROOT"

echo "=== NS-UX-120-CONSUME-SNAPSHOT-v1 | RUN_ALL ==="
echo "root=$ROOT"

# Resolve rg deterministically for LaunchAgent runs.
if [[ -x "/opt/homebrew/bin/rg" ]]; then
  RG_BIN="/opt/homebrew/bin/rg"
elif command -v rg >/dev/null 2>&1; then
  RG_BIN="rg"
else
  echo "FAIL: rg not found"
  exit 1
fi

DOC="docs/module_maps/module12_writingdesk_consume_snapshot_v1.md"
GUARD="scripts/guards/ns_ux_120_consume_snapshot_v1_run_all.sh"

ALLOWED_FILES=(
  "$DOC"
  "$GUARD"
)

is_allowed_path() {
  local path="$1"
  case "$path" in
    "$DOC"|"$GUARD") return 0 ;;
    *) return 1 ;;
  esac
}

is_ignored_cache() {
  local path="$1"
  # SSOT: docs/contract/guard_cache_ignore_policy_v1.md
  case "$path" in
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
    data/snapshots/*|data/snapshots/*/*|data/snapshots) return 0 ;;
    *.pyc) return 0 ;;
    *) return 1 ;;
  esac
}

echo "--- workspace status (tracked + untracked) ---"
git status --porcelain=v1 -uall

violations=()
while IFS= read -r line; do
  [[ -z "$line" ]] && continue
  if [[ "$line" == *" -> "* ]]; then
    path="${line##* -> }"
  else
    path="${line:3}"
  fi
  path="${path## }"
  path="${path%% }"

  if is_ignored_cache "$path"; then
    continue
  fi
  if ! is_allowed_path "$path"; then
    violations+=("$path")
  fi
done < <(git status --porcelain=v1 -uall)

if (( ${#violations[@]} > 0 )); then
  echo "FAIL: scope guard violations (only allowed files permitted)"
  printf '%s\n' "${violations[@]}"
  exit 1
fi

if [[ ! -f "$DOC" ]]; then
  echo "FAIL: missing SSOT doc: $DOC"
  exit 1
fi

echo "--- required token hits ---"
"$RG_BIN" -n "snapshot_id|snapshot_sha256|generation_result|evaluation_preview" "$DOC"

required_tokens=(
  "snapshot_id"
  "snapshot_sha256"
  "generation_result"
  "evaluation_preview"
)

for token in "${required_tokens[@]}"; do
  if ! "$RG_BIN" -q "$token" "$DOC"; then
    echo "FAIL: missing required token: $token"
    exit 1
  fi
done

forbidden_pattern="WritingDesk (MUST|SHALL) invoke PromptEngine|WritingDesk (MUST|SHALL) invoke Evaluator|WritingDesk (MUST|SHALL) mutate snapshot|WritingDesk (MUST|SHALL) bypass"

echo "--- forbidden token hits (expected 0) ---"
if "$RG_BIN" -n -S "$forbidden_pattern" .; then
  echo "FAIL: forbidden tokens detected"
  exit 1
fi

echo "PASS"
exit 0
