#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$ROOT_DIR"

TASK_ID="NS-OPS-P0-AUTOTEST-AUTO-RETAG-v1"

ALLOWED_1="scripts/guards/ns_p0_autotest_v1_run_all.sh"
ALLOWED_2="scripts/guards/ns_ops_p0_autotest_auto_retag_v1_run_all.sh"

SSOT="docs/contract/p0_autotest_auto_retag_policy_v1.md"
RETAG="scripts/release/retag_p0_head_v1.sh"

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
echo "=== EVD-1 SSOT dependency check ==="
[[ -f "$SSOT" ]] || fail "missing SSOT: $SSOT"
[[ -x "$RETAG" ]] || fail "missing or non-executable: $RETAG"
echo "OK: SSOT + retag script present"

echo
echo "=== EVD-2 static check: autotest conditional retag ==="
rg -n "AUTO-RETAG: P0 tags \\(autotest PASS\\)" "$ALLOWED_1" >/dev/null || fail "missing auto-retag marker in ns_p0_autotest_v1_run_all.sh"
rg -n "retag_p0_head_v1\\.sh" "$ALLOWED_1" >/dev/null || fail "missing retag call in ns_p0_autotest_v1_run_all.sh"
echo "OK: auto-retag marker + retag call present"

echo
echo "=== EVD-3 dynamic smoke: autotest triggers retag (main clean) ==="
CURRENT_BRANCH="$(git rev-parse --abbrev-ref HEAD)"
if [[ "$CURRENT_BRANCH" != "main" ]]; then
  echo "SKIP: smoke test runs only on main (current=${CURRENT_BRANCH})"
  echo "PASS"
  exit 0
fi

if [[ -n "$(git status --porcelain)" ]]; then
  fail "main must be clean for smoke test"
fi

echo "=== run autotest ==="
AUTO_OUT="$(bash "$ALLOWED_1")" || fail "autotest failed"
echo "$AUTO_OUT"
echo "$AUTO_OUT" | rg -n "AUTO-RETAG: P0 tags \\(autotest PASS\\)" >/dev/null || fail "auto-retag marker not observed"

echo
echo "PASS"
exit 0
