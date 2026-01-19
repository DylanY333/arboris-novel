#!/usr/bin/env bash
set -euo pipefail

root_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"

echo "=== MSWEA-FACTORY-CI-GATE-V1 ==="

gate_result=""
final_exit=0
finalize_gate() {
  local result="$1"
  local reason="${2:-}"
  if [ -n "${gate_result}" ] && [ "${gate_result}" != "${result}" ]; then
    echo "REASON=GATE_RESULT_CONFLICT"
    echo "GATE_RESULT=FAIL"
    exit 1
  fi
  gate_result="${result}"
  if [ -n "${reason}" ]; then
    echo "REASON=${reason}"
  fi
  echo "GATE_RESULT=${result}"
  exit "${final_exit}"
}

git_cmd() {
  if [ -n "${GIT_DIR:-}" ] && [ ! -e "$root_dir/.git" ]; then
    git --git-dir="${GIT_DIR}" --work-tree="$root_dir" "$@"
  else
    git -C "$root_dir" "$@"
  fi
}

echo "EVD-0=execbit-tree"
print_limit=20
echo "EXECBIT_TREE_PRINT_LIMIT=${print_limit}"
execbit_lines="$(git_cmd ls-files -s -- scripts/guards/*.sh)"
if [ -z "$execbit_lines" ]; then
  echo "EXECBIT_TREE_GUARD_COUNT=0"
  final_exit=1
  finalize_gate "FAIL" "EXECBIT_TREE_INVALID"
fi

invalid_count=0
guard_count=0
printed=0
while IFS= read -r line; do
  [ -z "$line" ] && continue
  mode="${line%% *}"
  path="${line##* }"
  guard_count=$((guard_count + 1))
  if [ "${printed}" -lt "${print_limit}" ]; then
    echo "EXECBIT_TREE path=${path} mode=${mode}"
    printed=$((printed + 1))
  fi
  if [ "$mode" != "100755" ]; then
    invalid_count=$((invalid_count + 1))
  fi
done <<< "$execbit_lines"

echo "EXECBIT_TREE_GUARD_COUNT=${guard_count}"
echo "EXECBIT_TREE_INVALID_COUNT=${invalid_count}"
if [ "${guard_count}" -eq 0 ] || [ "${invalid_count}" -ne 0 ]; then
  final_exit=1
  finalize_gate "FAIL" "EXECBIT_TREE_INVALID"
fi

echo "EVD-1=preflight"
if ! (cd "$root_dir" && ./scripts/guards/mswea_factory_preflight_gate_v1_run_all.sh); then
  final_exit=1
  finalize_gate "FAIL" "PRECHECK_FAIL"
fi

echo "EVD-2=hooks-research"
if ! (cd "$root_dir" && ./scripts/guards/mswea_hooks_research_gate_v1_run_all.sh); then
  final_exit=1
  finalize_gate "FAIL" "RESEARCH_GATE_FAIL"
fi

echo "EVD-3=hooks-smoke"
if ! (cd "$root_dir" && ./scripts/guards/mswea_hooks_smoke_v1_run_all.sh); then
  final_exit=1
  finalize_gate "FAIL" "HOOKS_SMOKE_FAIL"
fi

echo "MSWEA_FACTORY_CI_GATE_V1=PASS"
echo "exit=0"
final_exit=0
finalize_gate "PASS"
