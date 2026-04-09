#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
from pathlib import Path
from typing import Iterable, List, Optional

import tempfile


def _default_git_station_root() -> str:
    return str(Path.home() / "Dev" / "GitStation" / "arboris-novel-gitstation")


def resolve_tmp_dir(factory_root: Path, prefer_mktemp: bool = True) -> Path:
    """
    Local helper (single-file safe): resolve an allowed temp dir without relying on repo package imports.
    Uses <FACTORY_ROOT>/artifacts/tmp when possible.
    """
    base = factory_root / "artifacts" / "tmp"
    base.mkdir(parents=True, exist_ok=True)
    if prefer_mktemp:
        return Path(tempfile.mkdtemp(prefix="factory_tmp_", dir=str(base)))
    return base


def _resolve_factory_root(value: str) -> Optional[Path]:
    if value is None or value.strip() == "":
        return None
    if value.strip() == "/":
        return None
    path = Path(value).expanduser().resolve()
    if not path.is_absolute():
        return None
    if not path.exists():
        return None
    if not os.access(path, os.W_OK):
        return None
    return path


def _parse_merge_chain(value: str) -> List[str]:
    items = [item.strip() for item in value.split(",") if item.strip()]
    return items or ["ci/finalized", "main"]


def _validate_guards(repo_root: Path, guards: List[str]) -> Optional[str]:
    if not guards:
        return "GUARDS_EMPTY"
    for guard in guards:
        if not guard.startswith("./scripts/guards/"):
            return "GUARD_PATH_INVALID"
        guard_path = repo_root / guard.lstrip("./")
        if not guard_path.exists():
            return "GUARD_MISSING"
    return None


def _validate_add_files(add_files: List[str]) -> Optional[str]:
    if not add_files:
        return "ADD_FILES_EMPTY"
    return None


def _run_git(args: List[str], cwd: Path, env: dict) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["git"] + args,
        cwd=str(cwd),
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )


def _write_ready_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = path.with_name(f"{path.name}.tmp")
    tmp_path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    tmp_path.replace(path)


def _write_format_patch(
    repo_root: Path, factory_root: Path, add_files: List[str], patch_path: Path
) -> Optional[str]:
    tmp_dir = resolve_tmp_dir(factory_root=factory_root, prefer_mktemp=True)
    index_path = tmp_dir / "index"

    env = os.environ.copy()
    env["GIT_INDEX_FILE"] = str(index_path)
    env["GIT_WORK_TREE"] = str(repo_root)

    try:
        add_result = _run_git(["add"] + add_files, repo_root, env)
        if add_result.returncode != 0:
            return "GIT_ADD_FAILED"
        tree_result = _run_git(["write-tree"], repo_root, env)
        if tree_result.returncode != 0:
            return "GIT_WRITE_TREE_FAILED"
        tree_hash = tree_result.stdout.strip()
        parent_result = _run_git(["rev-parse", "HEAD"], repo_root, env)
        parent_hash = parent_result.stdout.strip() if parent_result.returncode == 0 else ""
        commit_args = ["commit-tree", tree_hash, "-m", "mswea-temp"]
        if parent_hash:
            commit_args.extend(["-p", parent_hash])
        commit_result = _run_git(commit_args, repo_root, env)
        if commit_result.returncode != 0:
            return "GIT_COMMIT_TREE_FAILED"
        commit_hash = commit_result.stdout.strip()
        format_result = _run_git(
            ["format-patch", "--stdout", "--no-stat", "--full-index", "--binary", f"{commit_hash}^!"],
            repo_root,
            env,
        )
        if format_result.returncode != 0:
            return "GIT_FORMAT_PATCH_FAILED"
        patch_path.parent.mkdir(parents=True, exist_ok=True)
        patch_path.write_text(format_result.stdout, encoding="utf-8")
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)
    return None


def parse_args(argv: Optional[Iterable[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="MSWEA factory make patch + ready v3")
    parser.add_argument("--task-id", required=True)
    parser.add_argument("--factory-root", required=True)
    parser.add_argument("--commit-message", required=True)
    parser.add_argument("--repo", default="arboris-novel-v1.1.0-enhanced")
    parser.add_argument(
        "--git-station-root",
        default=os.environ.get("GIT_STATION_ROOT", _default_git_station_root()),
    )
    parser.add_argument("--source-branch", default="task/next")
    parser.add_argument("--merge-chain", default="ci/finalized,main")
    parser.add_argument("--tag-name")
    parser.add_argument("--tag-message")
    parser.add_argument("--guards", action="append", default=[])
    parser.add_argument("--add-files", action="append", default=[])
    parser.add_argument("--dry-run", action="store_true", default=True)
    parser.add_argument("--no-dry-run", action="store_false", dest="dry_run")
    return parser.parse_args(argv)


def main(argv: Optional[Iterable[str]] = None) -> int:
    args = parse_args(argv)
    repo_root = Path.cwd()

    factory_root = _resolve_factory_root(args.factory_root)
    if factory_root is None:
        reason = "FACTORY_ROOT_EMPTY" if not args.factory_root or args.factory_root.strip() == "" else "FACTORY_ROOT_INVALID"
        print("FACTORY_ROOT_RESOLVED=")
        print("PATCH_PATH=")
        print("READY_JSON_PATH=")
        print("RESULT=FAIL")
        print(f"REASON_CODE={reason}")
        return 2

    guard_error = _validate_guards(repo_root, args.guards)
    if guard_error:
        print(f"FACTORY_ROOT_RESOLVED={factory_root}")
        print("PATCH_PATH=")
        print("READY_JSON_PATH=")
        print("RESULT=FAIL")
        print(f"REASON_CODE={guard_error}")
        return 1

    add_files_error = _validate_add_files(args.add_files)
    if add_files_error:
        print(f"FACTORY_ROOT_RESOLVED={factory_root}")
        print("PATCH_PATH=")
        print("READY_JSON_PATH=")
        print("RESULT=FAIL")
        print(f"REASON_CODE={add_files_error}")
        return 1

    patch_dir = factory_root / "artifacts" / "patches" / args.task_id
    patch_file = patch_dir / f"{args.task_id}.format.patch"
    ready_dir = factory_root / "decision_inbox" / "seal_requests"
    ready_file = ready_dir / f"{args.task_id}.ready.json"

    if args.dry_run:
        print(f"FACTORY_ROOT_RESOLVED={factory_root}")
        print(f"READY_JSON_PATH={ready_file}")
        print(f"PATCH_PATH={patch_file}")
        print("RESULT=PASS")
        print("REASON_CODE=OK")
        print("DRY_RUN=1")
        return 0

    patch_error = _write_format_patch(repo_root, factory_root, args.add_files, patch_file)
    if patch_error:
        print(f"FACTORY_ROOT_RESOLVED={factory_root}")
        print(f"PATCH_PATH={patch_file}")
        print("READY_JSON_PATH=")
        print("RESULT=FAIL")
        print(f"REASON_CODE={patch_error}")
        return 1

    merge_chain = _parse_merge_chain(args.merge_chain)
    payload = {
        "schema": "factory_seal_request_v1",
        "request_id": args.task_id,
        "repo": args.repo,
        "git_station_root": args.git_station_root,
        "source_branch": args.source_branch,
        "merge_chain": merge_chain,
        "guards": args.guards,
        "notes": f"commit_message: {args.commit_message}",
    }
    if args.tag_name or args.tag_message:
        payload["tag"] = {"name": args.tag_name or "", "message": args.tag_message or ""}

    _write_ready_json(ready_file, payload)

    print(f"FACTORY_ROOT_RESOLVED={factory_root}")
    print(f"READY_JSON_PATH={ready_file}")
    print(f"PATCH_PATH={patch_file}")
    print("RESULT=PASS")
    print("REASON_CODE=OK")
    print("DRY_RUN=0")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
