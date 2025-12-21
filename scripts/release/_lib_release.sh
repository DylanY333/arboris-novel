#!/usr/bin/env bash
set -euo pipefail

die() { echo "FAIL: $*"; exit 1; }

require_on_main() {
  local b
  b="$(git branch --show-current)"
  [[ "$b" == "main" ]] || die "must be on main (current=$b)"
}

require_clean_repo() {
  [[ -z "$(git status --porcelain)" ]] || { git status --porcelain; die "repo not clean"; }
}

require_file_exists() {
  local p="$1"
  [[ -f "$p" ]] || die "missing file: $p"
}

require_dir_exists() {
  local p="$1"
  [[ -d "$p" ]] || die "missing dir: $p"
}

require_tag_exists() {
  local tag="$1"
  [[ -n "$tag" ]] || return 0
  git rev-parse -q --verify "refs/tags/${tag}" >/dev/null || die "required tag not found: ${tag}"
  echo "OK: tag exists: ${tag}"
}

require_guard_pass() {
  local guard="$1"
  [[ -n "$guard" ]] || return 0
  [[ -f "$guard" ]] || die "guard not found: ${guard}"
  [[ -x "$guard" ]] || die "guard not executable: ${guard} (chmod +x \"${guard}\")"

  set +e
  bash "$guard"
  local code=$?
  set -e

  echo "guard_exit=$code"
  [[ $code -eq 0 ]] || die "guard failed (exit=$code)"
  echo "OK: guard PASS: ${guard}"
}

# Parse optional flags:
#   --guard <path> --tag <TAG>
parse_guard_tag_args() {
  GUARD=""
  TAG=""
  while [[ $# -gt 0 ]]; do
    case "$1" in
      --guard) GUARD="${2:-}"; shift 2;;
      --tag)   TAG="${2:-}"; shift 2;;
      -h|--help)
        echo "usage: $0 [--guard <path/to/guard.sh>] [--tag <TAG_NAME>]"
        exit 0
        ;;
      *) die "unknown arg: $1";;
    esac
  done
}
