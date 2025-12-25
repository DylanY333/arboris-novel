#!/usr/bin/env bash
set -euo pipefail
ROOT="$(git rev-parse --show-toplevel)"
cd "$ROOT"

TASK_ID="NS-OPS-FREEZE-P0-TAG-CHECK-v1"
ALLOWED_1="scripts/release/freeze_task.sh"
ALLOWED_2="scripts/guards/ns_ops_freeze_p0_tag_check_v1_run_all.sh"

is_cache_path() {
  local p="$1"
  case "$p" in
    .DS_Store|*/.DS_Store) return 0 ;;
    */__pycache__/*|__pycache__/*) return 0 ;;
    *.pyc) return 0 ;;
    artifacts/*) return 0 ;;
    _git_reclone/*) return 0 ;;
  esac
  return 1
}

fail() { echo "FAIL: $*" >&2; exit 1; }

echo "=== ${TASK_ID} | RUN_ALL ==="
echo "repo_root=${ROOT}"

echo
echo "=== EVD-0 workspace status (porcelain) ==="
git status --porcelain || true

echo
echo "=== EVD-0 scope guard (tracked + untracked, file-level, ignore caches) ==="
STATUS="$(git status --porcelain || true)"
if [[ -n "$STATUS" ]]; then
  while IFS= read -r line; do
    [[ -z "$line" ]] && continue
    path="${line:3}"
    # rename case: "R  old -> new"
    if [[ "$path" == *" -> "* ]]; then
      path="${path##* -> }"
    fi
    if is_cache_path "$path"; then
      continue
    fi
    if [[ "$path" != "$ALLOWED_1" && "$path" != "$ALLOWED_2" ]]; then
      fail "out-of-scope change detected: $path"
    fi
  done <<< "$STATUS"
fi
echo "OK: scope clean"

echo
echo "=== EVD-1 static check: task tag is NOT required to equal HEAD ==="
# We allow the task tag to differ from HEAD; so freeze_task must NOT enforce TASK_ID==HEAD.
# Guard: forbid direct patterns that force TASK_ID tag==HEAD.
if rg -n 'assert_tag_points_to_head\W*\$TASK_ID|tag_commit.*\=\=.*head.*TASK_ID|TASK_ID.*tag_commit.*\=\=.*HEAD' "$ALLOWED_1" >/dev/null 2>&1; then
  fail "freeze_task appears to enforce TASK_ID tag==HEAD (must be existence-only)"
fi
echo "OK: no TASK_ID==HEAD enforcement detected"

echo
echo "=== EVD-2 static check: freeze_task enforces P0 retag ==="
rg -n 'retag_p0_head_v1\.sh' "$ALLOWED_1" >/dev/null 2>&1 || fail "missing call to retag_p0_head_v1.sh"
echo "OK: freeze_task calls retag_p0_head_v1.sh"

echo
echo "PASS"
exit 0
