#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$ROOT_DIR"

TASK_ID="NS-OPS-P0-GATE-ADD-UX125-v1"

ALLOWED_1="scripts/guards/ns_p0_delivery_gate_v1_run_all.sh"
ALLOWED_2="scripts/guards/ns_ops_p0_gate_add_ux125_v1_run_all.sh"

DEP_1="scripts/guards/ns_ux_125_e2e_smoke_v1_run_all.sh"
DEP_2="scripts/guards/ns_p0_delivery_gate_v1_run_all.sh"
DEP_3="scripts/guards/ns_p0_autotest_v1_run_all.sh"

fail() {
  echo "FAIL: $*" >&2
  exit 1
}

is_cache_path() {
  local p="$1"
  case "$p" in
    .DS_Store|*/.DS_Store) return 0 ;;
    .pytest_cache/*|*/.pytest_cache/*) return 0 ;;
    __pycache__/*|*/__pycache__/*) return 0 ;;
    *.pyc) return 0 ;;
    artifacts/*|*/artifacts/*) return 0 ;;
  esac
  return 1
}

echo "=== ${TASK_ID} | RUN_ALL ==="
echo "root=${ROOT_DIR}"

echo
echo "=== EVD-0 workspace status (porcelain) ==="
git status --porcelain || true

echo
echo "=== EVD-1 scope guard (tracked + untracked, file-level, ignore caches) ==="
STATUS_LINES="$(git status --porcelain || true)"
if [[ -n "${STATUS_LINES}" ]]; then
  changed=()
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
    if [[ "$path" != "$ALLOWED_1" && "$path" != "$ALLOWED_2" ]]; then
      fail "out-of-scope change detected: ${path}"
    fi
  done <<< "${STATUS_LINES}"
  echo "changed:"
  for p in "${changed[@]}"; do
    echo "  - $p"
  done
fi

echo "OK: scope clean"

echo
echo "=== EVD-2 deps existence (MUST exist) ==="
[[ -f "$DEP_1" ]] || fail "missing dependency: $DEP_1"
[[ -f "$DEP_2" ]] || fail "missing dependency: $DEP_2"
[[ -f "$DEP_3" ]] || fail "missing dependency: $DEP_3"
echo "OK: deps exist"

echo
echo "=== EVD-3 rg hit: ux125 gate wired ==="
rg -n "ns_ux_125_e2e_smoke_v1_run_all.sh" "$ALLOWED_1" || fail "missing ux125 gate in delivery gate"

echo
echo "=== EVD-4 run p0 delivery gate (expect PASS/exit=0) ==="
bash scripts/guards/ns_p0_delivery_gate_v1_run_all.sh

echo
echo "PASS"
exit 0
