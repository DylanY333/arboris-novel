#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$ROOT_DIR"

TASK_ID="NS-OPS-RETAG-IN-FREEZE-v1"

ALLOWED_1="scripts/release/freeze_task.sh"
ALLOWED_2="scripts/guards/ns_ops_retag_in_freeze_v1_run_all.sh"

RETAG="scripts/release/retag_p0_head_v1.sh"
P0_AUTOTEST="scripts/guards/ns_p0_autotest_v1_run_all.sh"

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
echo "repo_root=${ROOT_DIR}"

echo
echo "=== EVD-0 workspace status (porcelain) ==="
git status --porcelain || true

echo
echo "=== EVD-0 scope guard (tracked + untracked, file-level, ignore caches) ==="
STATUS_LINES="$(git status --porcelain || true)"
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

    if [[ "$path" != "$ALLOWED_1" && "$path" != "$ALLOWED_2" ]]; then
      fail "out-of-scope change detected: ${path}"
    fi
  done <<< "${STATUS_LINES}"
fi
echo "OK: scope clean"

echo
echo "=== EVD-1 static check: freeze_task wires retag ==="
rg -n "retag_p0_head_v1\\.sh" "$ALLOWED_1" >/dev/null || fail "missing retag call in freeze_task.sh"
echo "OK: freeze_task references retag_p0_head_v1.sh"

echo
echo "=== EVD-2 dynamic smoke: retag + p0 autotest (main clean) ==="
CURRENT_BRANCH="$(git rev-parse --abbrev-ref HEAD)"
if [[ "$CURRENT_BRANCH" != "main" ]]; then
  echo "SKIP: EVD-2 smoke only runs on main (current=${CURRENT_BRANCH})"
  echo "PASS"
  exit 0
fi

CURRENT_BRANCH="$(git rev-parse --abbrev-ref HEAD)"
if [[ "$CURRENT_BRANCH" != "main" ]]; then
  fail "must run on main for smoke test (current=${CURRENT_BRANCH})"
fi

if [[ -n "$(git status --porcelain)" ]]; then
  fail "main must be clean for smoke test"
fi

[[ -x "$RETAG" ]] || fail "missing or non-executable: $RETAG"
[[ -x "$P0_AUTOTEST" ]] || fail "missing or non-executable: $P0_AUTOTEST"

echo "=== run retag ==="
bash "$RETAG"

echo "=== run p0 autotest ==="
bash "$P0_AUTOTEST"

echo
echo "PASS"
exit 0
