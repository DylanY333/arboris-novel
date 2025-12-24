#!/usr/bin/env bash
set -euo pipefail

ROOT="$(git rev-parse --show-toplevel)"
cd "$ROOT"

echo "=== NS-RAG-920-CANONICALPATHS-GUARD-v1 | RUN_ALL ==="
echo "root=$ROOT"

doc="docs/module_maps/module3_orchestrator_canonical_paths_v1.md"
guard="scripts/guards/ns_rag_920_canonicalpaths_guard_v1_run_all.sh"

allowed_file() {
  case "$1" in
    "$doc"|"$guard") return 0 ;;
    *) return 1 ;;
  esac
}

ignored_file() {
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

  if ignored_file "$path"; then
    continue
  fi
  if ! allowed_file "$path"; then
    violations+=("$path")
  fi
done < <(git status --porcelain=v1 -uall)

if (( ${#violations[@]} > 0 )); then
  echo "FAIL: scope guard violations (only allowed files permitted)"
  printf '%s\n' "${violations[@]}"
  exit 1
fi

if [[ ! -f "$doc" ]]; then
  echo "FAIL: missing canonical paths doc: $doc"
  exit 1
fi

extract_section() {
  local section="$1"
  awk -v header="$section" '
    $0 == "## " header {inside=1; next}
    /^## / {inside=0}
    inside && $0 !~ /^#/ && $0 != "" {print}
  ' "$doc"
}

runtime_paths=( )
while IFS= read -r line; do
  [[ -z "$line" ]] && continue
  runtime_paths+=("$line")
done < <(extract_section "CANONICAL_RUNTIME_PATHS")

test_paths=( )
while IFS= read -r line; do
  [[ -z "$line" ]] && continue
  test_paths+=("$line")
done < <(extract_section "CANONICAL_TEST_PATHS")

if (( ${#runtime_paths[@]} == 0 )); then
  echo "FAIL: empty CANONICAL_RUNTIME_PATHS"
  exit 1
fi

if (( ${#test_paths[@]} == 0 )); then
  echo "FAIL: empty CANONICAL_TEST_PATHS"
  exit 1
fi

for path in "${runtime_paths[@]}"; do
  if [[ ! -f "$path" ]]; then
    echo "FAIL: missing runtime path: $path"
    exit 1
  fi
done

for path in "${test_paths[@]}"; do
  if [[ ! -f "$path" ]]; then
    echo "FAIL: missing test path: $path"
    exit 1
  fi
done

echo "--- pytest (targeted, neutralize addopts) ---"
PYTHONPATH=backend pytest -q -o addopts= "${test_paths[@]}"

echo "PASS"
exit 0
