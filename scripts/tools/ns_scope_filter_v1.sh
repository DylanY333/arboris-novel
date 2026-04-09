#!/usr/bin/env bash
set -euo pipefail

is_excluded_path() {
  local p="$1"
  case "$p" in
    */artifacts/*) return 0 ;;
    */sandbox_repo/*) return 0 ;;
    */.tmp_repo_*/*) return 0 ;;
    */_trash_dupes/*) return 0 ;;
    */.git/*) return 0 ;;
    *) return 1 ;;
  esac
}

filter_in_scope() {
  while IFS= read -r line; do
    if ! is_excluded_path "$line"; then
      echo "$line"
    fi
  done
}

fail_if_excluded_present() {
  local found=0
  while IFS= read -r line; do
    if is_excluded_path "$line"; then
      echo "SCOPE_VIOLATION: $line"
      found=1
    fi
  done
  if [ "$found" -ne 0 ]; then
    exit 1
  fi
}
