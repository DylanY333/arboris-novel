#!/usr/bin/env bash
set -euo pipefail

emit4() {
  local gate="$1" owner="$2" next="$3" task_type="$4"
  echo "gate=${gate}"
  echo "owner=${owner}"
  echo "next=${next}"
  echo "task_type=${task_type}"
}

repo_root() { git rev-parse --show-toplevel; }

must_on_main_and_clean() {
  if [[ "${GX_ALLOW_NON_MAIN:-}" != "1" ]]; then
    test "$(git branch --show-current)" = "main" || { echo "FAIL: not on main"; exit 2; }
  fi
  test -z "$(git status --porcelain)" || { echo "FAIL: repo not clean"; git status --porcelain; exit 2; }
}
