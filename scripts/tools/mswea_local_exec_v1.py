#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import os
import shlex
import shutil
import subprocess
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional

AUDIT_SCHEMA = "local_exec_audit_v1"


class GitWriteBlockedError(Exception):
    pass


def _append_jsonl(path: Path, payload: Dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    line = json.dumps(payload, sort_keys=True)
    with path.open("a", encoding="utf-8") as handle:
        handle.write(line + "\n")


def _read_json(path: Path) -> Dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _manifest_paths(inbox_dir: Path) -> List[Path]:
    if not inbox_dir.exists():
        return []
    return sorted(inbox_dir.glob("*.json"), key=lambda p: p.name)


def _acquire_lock(lock_dir: Path) -> bool:
    try:
        lock_dir.mkdir(parents=True, exist_ok=False)
        return True
    except FileExistsError:
        return False


def _release_lock(lock_dir: Path) -> None:
    if lock_dir.exists():
        shutil.rmtree(lock_dir)


def _is_git_write_blocked(stderr: str) -> bool:
    lowered = stderr.lower()
    markers = [
        "index.lock",
        "orig_head.lock",
        "cannot lock",
        "unable to create",
        "operation not permitted",
        "permission denied",
    ]
    return any(marker in lowered for marker in markers)


def _validate_manifest(data: Dict[str, Any]) -> Optional[str]:
    required = ["id", "task_id", "patch_path", "target_branch", "merge_chain", "commit_message"]
    missing = [key for key in required if key not in data]
    if missing:
        return f"missing_fields={','.join(missing)}"
    return None


def _command_to_string(args: List[str]) -> str:
    return " ".join(shlex.quote(part) for part in args)


def _build_commands(
    manifest: Dict[str, Any],
    patch_path: Path,
    git_station_root: Path,
    remote: str,
) -> List[List[str]]:
    target_branch = manifest["target_branch"]
    merge_chain = bool(manifest["merge_chain"])
    tag_name = manifest.get("tag_name")
    commit_message = manifest["commit_message"]

    commands: List[List[str]] = []
    commands.append(["git", "-C", str(git_station_root), "checkout", target_branch])
    commands.append(
        [
            "git",
            "-C",
            str(git_station_root),
            "apply",
            "--index",
            str(patch_path),
        ]
    )
    commands.append(
        [
            "git",
            "-C",
            str(git_station_root),
            "commit",
            "-m",
            commit_message,
        ]
    )

    if merge_chain:
        commands.append(["git", "-C", str(git_station_root), "checkout", "ci/finalized"])
        commands.append(
            [
                "git",
                "-C",
                str(git_station_root),
                "merge",
                "task/next",
            ]
        )
        commands.append(["git", "-C", str(git_station_root), "checkout", "main"])
        commands.append(
            [
                "git",
                "-C",
                str(git_station_root),
                "merge",
                "ci/finalized",
            ]
        )

    if tag_name:
        commands.append(
            [
                "git",
                "-C",
                str(git_station_root),
                "tag",
                "-a",
                tag_name,
                "-m",
                commit_message,
            ]
        )

    commands.append(["git", "-C", str(git_station_root), "push", remote, target_branch])
    if merge_chain:
        commands.append(["git", "-C", str(git_station_root), "push", remote, "ci/finalized"])
        commands.append(["git", "-C", str(git_station_root), "push", remote, "main"])
    if tag_name:
        commands.append(["git", "-C", str(git_station_root), "push", remote, tag_name])

    return commands


def _run_command(args: List[str]) -> subprocess.CompletedProcess:
    return subprocess.run(args, capture_output=True, text=True, check=False)


def _record_audit(
    audit_path: Path,
    task_id: str,
    mode: str,
    result: str,
    command: str,
    exit_code: int,
    reason: Optional[str] = None,
    notes: Optional[str] = None,
) -> None:
    payload: Dict[str, Any] = {
        "schema_version": AUDIT_SCHEMA,
        "task_id": task_id,
        "mode": mode,
        "result": result,
        "command": command,
        "exit_code": exit_code,
    }
    if reason:
        payload["reason"] = reason
    if notes:
        payload["notes"] = notes
    _append_jsonl(audit_path, payload)


def _move_manifest(manifest_path: Path, patch_path: Path, dest_dir: Path) -> None:
    dest_dir.mkdir(parents=True, exist_ok=True)
    shutil.move(str(manifest_path), str(dest_dir / manifest_path.name))
    if patch_path.exists():
        shutil.move(str(patch_path), str(dest_dir / patch_path.name))


def run_local_exec(
    artifacts_root: Path,
    git_station_root: Path,
    remote: str,
    apply_mode: bool,
    run_command=_run_command,
) -> int:
    base_dir = artifacts_root / "mswea" / "local_exec"
    inbox_dir = base_dir / "inbox"
    applied_dir = base_dir / "applied"
    failed_dir = base_dir / "failed"
    lock_dir = base_dir / "lock"
    audit_path = base_dir / "audit_v1.jsonl"

    mode = "APPLY" if apply_mode else "DRY_RUN"

    if not _acquire_lock(lock_dir):
        _record_audit(
            audit_path,
            task_id="",
            mode=mode,
            result="BLOCKED",
            command="LOCK_HELD",
            exit_code=0,
            reason="LOCK_HELD",
        )
        print("BLOCKED_BY_LOCK=1")
        return 0

    try:
        for manifest_path in _manifest_paths(inbox_dir):
            manifest = _read_json(manifest_path)
            error = _validate_manifest(manifest)
            task_id = str(manifest.get("task_id", ""))
            patch_rel = manifest.get("patch_path", "")
            patch_path = inbox_dir / patch_rel

            if error:
                _record_audit(
                    audit_path,
                    task_id=task_id,
                    mode=mode,
                    result="FAIL",
                    command="VALIDATE_MANIFEST",
                    exit_code=1,
                    reason=error,
                )
                _move_manifest(manifest_path, patch_path, failed_dir)
                continue

            commands = _build_commands(manifest, patch_path, git_station_root, remote)
            if not apply_mode:
                for args in commands:
                    command_str = _command_to_string(args)
                    print(command_str)
                    _record_audit(
                        audit_path,
                        task_id=task_id,
                        mode=mode,
                        result="PASS",
                        command=command_str,
                        exit_code=0,
                    )
                _move_manifest(manifest_path, patch_path, applied_dir)
                continue

            result = "PASS"
            for args in commands:
                command_str = _command_to_string(args)
                completed = run_command(args)
                exit_code = completed.returncode
                stderr = completed.stderr or ""
                if exit_code != 0 and _is_git_write_blocked(stderr):
                    result = "BLOCKED"
                    _record_audit(
                        audit_path,
                        task_id=task_id,
                        mode=mode,
                        result=result,
                        command=command_str,
                        exit_code=exit_code,
                        reason="GIT_WRITE_BLOCKED",
                        notes="NEXT_STEP=run_git_write_fix_pack_v1",
                    )
                    print("BLOCKED_BY_GIT_WRITE=1")
                    print("NEXT_STEP=run_git_write_fix_pack_v1")
                    break
                if exit_code != 0:
                    result = "FAIL"
                    _record_audit(
                        audit_path,
                        task_id=task_id,
                        mode=mode,
                        result=result,
                        command=command_str,
                        exit_code=exit_code,
                    )
                    break
                _record_audit(
                    audit_path,
                    task_id=task_id,
                    mode=mode,
                    result="PASS",
                    command=command_str,
                    exit_code=exit_code,
                )

            dest_dir = applied_dir if result == "PASS" else failed_dir
            _move_manifest(manifest_path, patch_path, dest_dir)
    finally:
        _release_lock(lock_dir)

    return 0


def parse_args(argv: Optional[Iterable[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="MSWEA local executor v1")
    parser.add_argument("--artifacts-root", default=None)
    parser.add_argument("--git-station-root", default=None)
    parser.add_argument("--remote", default=None)
    return parser.parse_args(argv)


def main(argv: Optional[Iterable[str]] = None) -> int:
    args = parse_args(argv)
    artifacts_root = Path(
        args.artifacts_root or os.environ.get("MSWEA_ARTIFACTS_ROOT", "artifacts")
    )
    git_station_root = Path(
        args.git_station_root
        or os.environ.get("GIT_STATION_ROOT", os.path.expanduser("~/Dev/GitStation/arboris-novel-gitstation"))
    )
    remote = args.remote or os.environ.get("REMOTE_NAME_OR_URL", "bshare")
    apply_mode = os.environ.get("MSWEA_LOCAL_EXEC_APPLY") == "1"

    return run_local_exec(artifacts_root, git_station_root, remote, apply_mode)


if __name__ == "__main__":
    raise SystemExit(main())
