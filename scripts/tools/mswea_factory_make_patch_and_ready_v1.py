#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import os
import subprocess
import tempfile
from pathlib import Path
from typing import Iterable, List, Optional


def _default_git_station_root() -> str:
    return str(Path.home() / "Dev" / "GitStation" / "arboris-novel-gitstation")


def _ensure_factory_root(factory_root: str) -> Optional[Path]:
    if not factory_root or factory_root.strip() == "" or factory_root.strip() == "/":
        return None
    path = Path(factory_root).expanduser().resolve()
    if not path.exists():
        return None
    return path


def _parse_merge_chain(value: str) -> List[str]:
    items = [item.strip() for item in value.split(",") if item.strip()]
    return items or ["ci/finalized", "main"]


def _validate_guards(guards: List[str]) -> Optional[str]:
    if not guards:
        return "GUARDS_EMPTY"
    for guard in guards:
        if not guard.startswith("./scripts/guards/"):
            return "GUARD_PATH_INVALID"
    return None


def _validate_add_files(add_files: List[str]) -> Optional[str]:
    if not add_files:
        return "ADD_FILES_EMPTY"
    return None


def _run_git(args: List[str], cwd: Path) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["git"] + args,
        cwd=str(cwd),
        capture_output=True,
        text=True,
        check=False,
    )


def _write_ready_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile("w", delete=False, dir=str(path.parent)) as handle:
        handle.write(json.dumps(payload, indent=2, sort_keys=True) + "\n")
        tmp_path = Path(handle.name)
    tmp_path.replace(path)


def parse_args(argv: Optional[Iterable[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="MSWEA factory make patch + ready v1")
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
    factory_root = _ensure_factory_root(args.factory_root)
    if factory_root is None:
        print("FACTORY_ROOT_INVALID=1")
        return 2

    guard_error = _validate_guards(args.guards)
    if guard_error:
        print(f"ERROR={guard_error}")
        return 1
    add_files_error = _validate_add_files(args.add_files)
    if add_files_error:
        print(f"ERROR={add_files_error}")
        return 1

    repo_root = Path.cwd()
    patch_dir = factory_root / "artifacts" / "patches" / args.task_id
    patch_dir.mkdir(parents=True, exist_ok=True)
    patch_path = patch_dir / f"{args.task_id}.cached.patch"

    add_result = _run_git(["add"] + args.add_files, repo_root)
    if add_result.returncode != 0:
        print("ERROR=GIT_ADD_FAILED")
        return 1
    try:
        diff_result = _run_git(["--no-pager", "diff", "--cached", "-U20"], repo_root)
        if diff_result.returncode != 0:
            print("ERROR=GIT_DIFF_FAILED")
            return 1
        patch_path.write_text(diff_result.stdout, encoding="utf-8")
    finally:
        _run_git(["reset"], repo_root)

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
        payload["tag"] = {
            "name": args.tag_name or "",
            "message": args.tag_message or "",
        }

    ready_dir = factory_root / "decision_inbox" / "seal_requests"
    ready_path = ready_dir / f"{args.task_id}.ready.json"
    _write_ready_json(ready_path, payload)

    print(f"DRY_RUN={1 if args.dry_run else 0}")
    print(f"PATCH_PATH={patch_path}")
    print(f"READY_JSON_PATH={ready_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
