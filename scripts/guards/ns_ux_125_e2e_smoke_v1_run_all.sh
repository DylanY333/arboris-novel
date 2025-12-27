#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$ROOT_DIR"

TASK_ID="NS-UX-125-WritingDesk-E2E-Smoke-v1"

ALLOWED_1="backend/app/services/writingdesk/e2e_smoke_v1.py"
ALLOWED_2="backend/tests/writingdesk/test_e2e_smoke_v1.py"
ALLOWED_3="scripts/guards/ns_ux_125_e2e_smoke_v1_run_all.sh"

DEP_1="docs/module_maps/module12_writingdesk_consume_snapshot_v1.md"
DEP_2="openspec/specs/prompt_engine/pe_e2e_dependencies_v1.md"
DEP_3="scripts/guards/ns_pe_911_e2e_fullloop_v1_run_all.sh"
DEP_4="backend/app/services/writingdesk/consume_snapshot_api_v1.py"
DEP_5="backend/app/services/writingdesk/snapshot_viewmodel_v1.py"
DEP_6="backend/app/services/writingdesk/minimal_view_v1.py"

fail() {
  echo "FAIL: $*" >&2
  exit 1
}

is_cache_path() {
  local p="$1"
  # SSOT: docs/contract/guard_cache_ignore_policy_v1.md
  case "$p" in
    .DS_Store|*/.DS_Store) return 0 ;;
    .pytest_cache/*|*/.pytest_cache/*) return 0 ;;
    __pycache__/*|*/__pycache__/*) return 0 ;;
    *.pyc) return 0 ;;
    artifacts/*|*/artifacts/*) return 0 ;;
    data/snapshots/*|data/snapshots/*/*|data/snapshots) return 0 ;;
  esac
  return 1
}

echo "=== ${TASK_ID} | RUN_ALL ==="
echo "root=${ROOT_DIR}"

echo
echo "=== EVD-0 workspace status (porcelain) ==="
git status --porcelain -uall || true

echo
echo "=== EVD-0 scope guard (tracked + untracked, file-level, ignore caches) ==="
STATUS_LINES="$(git status --porcelain -uall || true)"
declare -a changed=()
if [[ -n "${STATUS_LINES}" ]]; then
  while IFS= read -r line; do
    [[ -z "$line" ]] && continue
    rest="${line:3}"
    if [[ "$rest" == *" -> "* ]]; then
      path="${rest##* -> }"
    else
      path="$rest"
    fi

    if is_cache_path "$path"; then
      continue
    fi

    changed+=("$path")
    if [[ "$path" != "$ALLOWED_1" && "$path" != "$ALLOWED_2" && "$path" != "$ALLOWED_3" ]]; then
      fail "out-of-scope change detected: ${path}"
    fi
  done <<< "${STATUS_LINES}"
  if (( ${#changed[@]} > 0 )); then
    echo "changed:"
    for p in "${changed[@]}"; do
      echo "  - $p"
    done
  fi
fi

echo "OK: scope clean"

echo
echo "=== EVD-1 deps existence (MUST exist) ==="
[[ -f "$DEP_1" ]] || fail "missing dependency: $DEP_1"
[[ -f "$DEP_2" ]] || fail "missing dependency: $DEP_2"
[[ -f "$DEP_3" ]] || fail "missing dependency: $DEP_3"
[[ -f "$DEP_4" ]] || fail "missing dependency: $DEP_4"
[[ -f "$DEP_5" ]] || fail "missing dependency: $DEP_5"
[[ -f "$DEP_6" ]] || fail "missing dependency: $DEP_6"
echo "OK: deps exist"

echo
echo "=== EVD-2 SSOT mode check (SNAPSHOT_ONLY) ==="
rg -n "LLM_INVOKE_MODE:\s*SNAPSHOT_ONLY" "$DEP_2" >/dev/null || fail "missing token: LLM_INVOKE_MODE: SNAPSHOT_ONLY"
echo "OK: snapshot_only"

echo
echo "=== EVD-3 py_compile ==="
PYTHONPYCACHEPREFIX="/tmp/ns_ux_125_pycache" python3 -m py_compile "$ALLOWED_1"
echo "OK: py_compile"

echo
echo "=== EVD-4 pytest targeted (neutralize addopts) ==="
PYTHONPATH=backend pytest -q -o addopts= backend/tests/writingdesk/test_e2e_smoke_v1.py

echo
echo "PASS"
exit 0
