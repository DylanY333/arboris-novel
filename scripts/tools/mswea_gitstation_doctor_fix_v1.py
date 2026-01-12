#!/usr/bin/env python3
from __future__ import annotations

import argparse
import os
import shutil
import subprocess
from pathlib import Path
from typing import Iterable, List, Optional


LOCK_FILES = ("index.lock", "ORIG_HEAD.lock", "HEAD.lock", "shallow.lock")
REASON_LOCK_FILES = "LOCK_FILES_REMOVED"
REASON_REBASE_RESIDUE = "REBASE_RESIDUE_REMOVED"
REASON_SWAP_FILES = "SWAP_FILES_REMOVED"
REASON_UNTRACKED = "UNTRACKED_FILES_PRESENT"
REASON_GUARD_EXEC = "GUARD_EXEC_BITS_FIXED"
REASON_OK = "OK"
REASON_BLOCKED = "BLOCKED"


def _run_git(args: List[str], repo_root: Path) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["git"] + args,
        cwd=str(repo_root),
        capture_output=True,
        text=True,
        check=False,
    )


def _emit(check_item: str, action: str, reason_code: str, summary: str) -> None:
    print(f"CHECK_ITEM={check_item}")
    print(f"ACTION={action}")
    print(f"REASON_CODE={reason_code}")
    print(f"FIX_SUMMARY={summary}")


def _fix_git_locks(repo_root: Path) -> None:
    git_dir = repo_root / ".git"
    if not git_dir.exists():
        _emit("git_lock_files", "BLOCKED", REASON_BLOCKED, "git_dir_missing")
        return
    removed = []
    for name in LOCK_FILES:
        path = git_dir / name
        if path.exists():
            path.unlink()
            removed.append(name)
    if removed:
        _emit("git_lock_files", "FIXED", REASON_LOCK_FILES, f"removed={len(removed)}")
    else:
        _emit("git_lock_files", "FIXED", REASON_OK, "none")


def _fix_rebase_residue(repo_root: Path) -> None:
    git_dir = repo_root / ".git"
    targets = [git_dir / "rebase-apply", git_dir / "rebase-merge"]
    removed = []
    for path in targets:
        if path.exists():
            shutil.rmtree(path)
            removed.append(path.name)
    if removed:
        _emit("rebase_residue", "FIXED", REASON_REBASE_RESIDUE, f"removed={len(removed)}")
    else:
        _emit("rebase_residue", "FIXED", REASON_OK, "none")


def _fix_swap_files(repo_root: Path) -> None:
    targets = [path for path in repo_root.rglob("*") if path.suffix in (".swp", ".swo")]
    for path in targets:
        path.unlink()
    if targets:
        _emit("swap_files", "FIXED", REASON_SWAP_FILES, f"removed={len(targets)}")
    else:
        _emit("swap_files", "FIXED", REASON_OK, "none")


def _check_untracked(repo_root: Path) -> None:
    result = _run_git(["status", "--porcelain"], repo_root)
    untracked = [line for line in result.stdout.splitlines() if line.startswith("??")]
    if untracked:
        _emit("untracked_files", "BLOCKED", REASON_UNTRACKED, f"count={len(untracked)}")
    else:
        _emit("untracked_files", "FIXED", REASON_OK, "none")


def _fix_guard_exec_bits(repo_root: Path) -> None:
    guards_dir = repo_root / "scripts" / "guards"
    if not guards_dir.exists():
        _emit("guard_exec_bits", "BLOCKED", REASON_BLOCKED, "guards_dir_missing")
        return
    missing = []
    for path in guards_dir.glob("*.sh"):
        if not os.access(path, os.X_OK):
            missing.append(path)
    for path in missing:
        path.chmod(path.stat().st_mode | 0o111)
    if missing:
        _emit("guard_exec_bits", "FIXED", REASON_GUARD_EXEC, f"fixed={len(missing)}")
    else:
        _emit("guard_exec_bits", "FIXED", REASON_OK, "none")


def parse_args(argv: Optional[Iterable[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="MSWEA git station doctor fix v1")
    parser.add_argument("--repo-root", required=True)
    return parser.parse_args(argv)


def main(argv: Optional[Iterable[str]] = None) -> int:
    args = parse_args(argv)
    repo_root = Path(args.repo_root).expanduser().resolve()
    _fix_git_locks(repo_root)
    _fix_rebase_residue(repo_root)
    _fix_swap_files(repo_root)
    _check_untracked(repo_root)
    _fix_guard_exec_bits(repo_root)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
