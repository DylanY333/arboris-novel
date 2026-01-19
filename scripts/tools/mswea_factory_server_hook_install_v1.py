#!/usr/bin/env python3
"""Install a pre-receive hook into a target bare repository."""
from __future__ import annotations

import argparse
import stat
from pathlib import Path


HOOK_TEMPLATE = """#!/usr/bin/env bash
set -euo pipefail

hook_dir="$(cd "$(dirname "$0")" && pwd)"
git_dir="$(cd "$hook_dir/.." && pwd)"
if [ ! -d "$git_dir" ]; then
  echo "MISSING_GIT_DIR=$git_dir"
  exit 1
fi

run_gate_for_ref() {
  local new_sha="$1"
  local ref_name="$2"
  local tmp_dir
  local worktree_dir
  local object_dir
  local alt_object_dirs
  local alternates_file
  tmp_dir="$(mktemp -d)"
  worktree_dir="$tmp_dir/worktree"
  object_dir="${GIT_OBJECT_DIRECTORY:-}"
  alt_object_dirs="${GIT_ALTERNATE_OBJECT_DIRECTORIES:-}"
  cleanup() {
    rm -rf "$tmp_dir"
  }
  trap cleanup RETURN

  env -u GIT_DIR -u GIT_WORK_TREE -u GIT_INDEX_FILE \
    git init -q "$worktree_dir"
  alternates_file="$worktree_dir/.git/objects/info/alternates"
  mkdir -p "$(dirname "$alternates_file")"
  : > "$alternates_file"
  if [ -n "$object_dir" ]; then
    echo "$object_dir" >> "$alternates_file"
  fi
  if [ -n "$alt_object_dirs" ]; then
    IFS=':' read -r -a alt_dirs <<< "$alt_object_dirs"
    for dir in "${alt_dirs[@]}"; do
      if [ -n "$dir" ]; then
        echo "$dir" >> "$alternates_file"
      fi
    done
  fi
  if [ -d "$git_dir/objects" ]; then
    echo "$git_dir/objects" >> "$alternates_file"
  fi

  GIT_DIR="$worktree_dir/.git" GIT_WORK_TREE="$worktree_dir" \
    GIT_INDEX_FILE="$worktree_dir/.git/index" git read-tree "$new_sha"
  GIT_DIR="$worktree_dir/.git" GIT_WORK_TREE="$worktree_dir" \
    GIT_INDEX_FILE="$worktree_dir/.git/index" git checkout-index -a -f >/dev/null
  printf '%s\n' "$new_sha" > "$worktree_dir/.git/HEAD"
  if [ ! -f "$worktree_dir/scripts/ci/mswea_factory_ci_gate_v1.sh" ]; then
    echo "MISSING_CI_GATE=1 ref=$ref_name"
    return 1
  fi

  (cd "$worktree_dir" && env -u GIT_DIR -u GIT_WORK_TREE -u GIT_INDEX_FILE \
    ./scripts/ci/mswea_factory_ci_gate_v1.sh)
}

while read -r old_sha new_sha ref_name; do
  if [ -z "${old_sha}" ]; then
    continue
  fi
  if [ "$new_sha" = "0000000000000000000000000000000000000000" ]; then
    echo "SKIP_DELETE ref=$ref_name"
    continue
  fi
  run_gate_for_ref "$new_sha" "$ref_name"
  rc=$?
  if [ "$rc" -ne 0 ]; then
    echo "HOOK_STAGE=GATE_FAIL ref=$ref_name"
    exit "$rc"
  fi
done
exit 0
"""


def _ensure_exec(path: Path) -> None:
    mode = path.stat().st_mode
    exec_bits = stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH
    if (mode & exec_bits) != exec_bits:
        path.chmod(mode | exec_bits)


def _resolve_bare_git_dir(candidate: Path) -> Path:
    if not candidate.exists():
        raise SystemExit(f"Bare git dir missing: {candidate}")
    head_path = candidate / "HEAD"
    objects_path = candidate / "objects"
    if not head_path.is_file() or not objects_path.is_dir():
        raise SystemExit(f"Not a bare git directory: {candidate}")
    return candidate


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bare-git-dir", required=True, help="Target bare repo path")
    args = parser.parse_args()

    bare_git_dir = _resolve_bare_git_dir(Path(args.bare_git_dir).resolve())
    hooks_dir = bare_git_dir / "hooks"
    hooks_dir.mkdir(parents=True, exist_ok=True)

    hook_path = hooks_dir / "pre-receive"
    hook_bytes = HOOK_TEMPLATE.encode("utf-8")
    if hook_path.exists():
        if hook_path.read_bytes() != hook_bytes:
            hook_path.write_bytes(hook_bytes)
    else:
        hook_path.write_bytes(hook_bytes)
    _ensure_exec(hook_path)

    print(f"Installed pre-receive hook at {hook_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
