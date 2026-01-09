#!/usr/bin/env python3
from __future__ import annotations

import argparse
import importlib.util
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
    lock_dir.mkdir(parents=True, exist_ok=True)
    lock_path = lock_dir / "lock"
    try:
        with lock_path.open("x", encoding="utf-8"):
            pass
        return True
    except FileExistsError:
        return False


def _release_lock(lock_dir: Path) -> None:
    lock_path = lock_dir / "lock"
    if lock_path.exists():
        lock_path.unlink()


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


def _try_lock(path: Path) -> bool:
    try:
        with path.open("x", encoding="utf-8"):
            pass
        path.unlink()
        return True
    except FileExistsError:
        return False
    except OSError:
        return False


def _check_lock_pair(git_dir: Path) -> bool:
    return _try_lock(git_dir / "index.lock") and _try_lock(git_dir / "ORIG_HEAD.lock")


def _print_git_station_setup_block() -> None:
    print("mkdir -p ~/Dev/GitStation")
    print("cd ~/Dev/GitStation")
    print("git clone /Users/dylanyeh/git-remotes/arboris-novel.git arboris-novel-gitstation")
    print("cd arboris-novel-gitstation")
    print("sudo chown -R \"$(whoami)\":staff .git")
    print("sudo chmod -R u+rwX .git")
    print("touch .git/index.lock && rm .git/index.lock")
    print("touch .git/ORIG_HEAD.lock && rm .git/ORIG_HEAD.lock")
    print(
        "echo 'export GIT_STATION_ROOT=\"${HOME}/Dev/GitStation/arboris-novel-gitstation\"' >> ~/.zshrc"
    )
    print("source ~/.zshrc")


def _preflight_git_station(station_root: Path) -> bool:
    if not station_root.is_dir():
        return False
    git_dir = station_root / ".git"
    if not git_dir.is_dir():
        return False
    return _check_lock_pair(git_dir)


def _preflight_repo_git_write(repo_root: Path) -> bool:
    git_dir = repo_root / ".git"
    if not git_dir.is_dir():
        return False
    return _check_lock_pair(git_dir)


def _record_preflight_blocked(
    audit_path: Path,
    blocked_station: bool,
    blocked_git_write: bool,
) -> None:
    reasons = []
    if blocked_station:
        reasons.append("GIT_STATION")
    if blocked_git_write:
        reasons.append("GIT_WRITE")
    reason = ",".join(reasons) if reasons else "UNKNOWN"
    _append_jsonl(
        audit_path,
        {
            "schema_version": AUDIT_SCHEMA,
            "task_id": "",
            "mode": "LOCAL_EXEC",
            "result": "BLOCKED",
            "command": "PREFLIGHT",
            "exit_code": 0,
            "reason": reason,
        },
    )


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
    apply_class: Optional[str] = None,
    policy_gate: Optional[str] = None,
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
    if apply_class:
        payload["apply_class"] = apply_class
    if policy_gate:
        payload["policy_gate"] = policy_gate
    _append_jsonl(audit_path, payload)


def _record_run_audit(
    audit_path: Path,
    mode: str,
    run_result: str,
    reason: str,
) -> None:
    payload: Dict[str, Any] = {
        "schema_version": AUDIT_SCHEMA,
        "mode": mode,
        "run_result": run_result,
        "reason": reason,
    }
    _append_jsonl(audit_path, payload)


def _move_manifest(manifest_path: Path, patch_path: Path, dest_dir: Path) -> None:
    dest_dir.mkdir(parents=True, exist_ok=True)
    shutil.move(str(manifest_path), str(dest_dir / manifest_path.name))
    if patch_path.exists():
        shutil.move(str(patch_path), str(dest_dir / patch_path.name))


def _emit_jobs_moved(jobs_moved: bool) -> None:
    print(f"JOBS_MOVED={1 if jobs_moved else 0}")


def _classify_patch_apply(
    patch_path: Path,
    git_station_root: Path,
    run_command,
) -> str:
    check_args = [
        "git",
        "-C",
        str(git_station_root),
        "apply",
        "--check",
        str(patch_path),
    ]
    completed = run_command(check_args)
    if completed.returncode == 0:
        return "APPLY_OK"
    if _is_git_write_blocked(completed.stderr or ""):
        return "ENV_BLOCKED"

    reverse_args = [
        "git",
        "-C",
        str(git_station_root),
        "apply",
        "-R",
        "--check",
        str(patch_path),
    ]
    completed = run_command(reverse_args)
    if completed.returncode == 0:
        return "ALREADY_APPLIED"
    if _is_git_write_blocked(completed.stderr or ""):
        return "ENV_BLOCKED"
    return "CONFLICT"


def _policy_gate_decision(repo_root: Path, manifest: Dict[str, Any]) -> str:
    gate_path = (
        repo_root
        / "tools"
        / "mswea"
        / "mswea_core"
        / "policy_gate"
        / "local_exec_gate_v1.py"
    )
    if not gate_path.exists():
        return "SKIP"

    spec = importlib.util.spec_from_file_location("mswea_local_exec_policy_gate_v1", gate_path)
    if spec is None or spec.loader is None:
        return "BLOCK"
    module = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(module)
    except Exception:
        return "BLOCK"

    gate_fn = getattr(module, "policy_gate_allow", None)
    if gate_fn is None:
        return "BLOCK"
    try:
        allowed = bool(gate_fn(manifest))
    except Exception:
        return "BLOCK"
    return "ALLOW" if allowed else "BLOCK"


def run_local_exec(
    artifacts_root: Path,
    git_station_root: Path,
    remote: str,
    apply_mode: bool,
    repo_root: Optional[Path] = None,
    run_command=_run_command,
) -> int:
    resolved_artifacts = artifacts_root.resolve()
    base_dir = resolved_artifacts / "mswea" / "local_exec"
    inbox_dir = base_dir / "inbox"
    applied_dir = base_dir / "applied"
    failed_dir = base_dir / "failed"
    lock_dir = base_dir / "lock"
    audit_path = base_dir / "audit_v1.jsonl"
    jobs_moved = False

    inbox_exists_before = inbox_dir.exists()
    inbox_dir.mkdir(parents=True, exist_ok=True)
    applied_dir.mkdir(parents=True, exist_ok=True)
    failed_dir.mkdir(parents=True, exist_ok=True)
    lock_dir.mkdir(parents=True, exist_ok=True)

    mode = "APPLY" if apply_mode else "DRY_RUN"
    manifests = _manifest_paths(inbox_dir)

    print(f"LOCAL_EXEC_MODE={mode}")
    print(f"ARTIFACTS_ROOT_RESOLVED={resolved_artifacts}")
    print(f"LOCAL_EXEC_ROOT={base_dir}")
    print(f"INBOX_DIR={inbox_dir}")
    print(f"INBOX_EXISTS={1 if inbox_exists_before else 0}")
    print(f"INBOX_JOBS_FOUND={len(manifests)}")
    print(f"LOCK_DIR={lock_dir}")
    print(f"AUDIT_PATH={audit_path}")

    repo_root = repo_root or Path.cwd()
    station_ok = _preflight_git_station(git_station_root)
    repo_ok = _preflight_repo_git_write(repo_root)

    if not station_ok or not repo_ok:
        print("LOCAL_EXEC_PREFLIGHT=BLOCKED")
        if not station_ok:
            print("BLOCKED_BY_GIT_STATION=1")
        if not repo_ok:
            print("BLOCKED_BY_GIT_WRITE=1")
        print("NEXT_STEP=create_git_station_or_fix_permissions")
        print("FIX_PACK=mswea_git_write_fix_pack_v1")
        _print_git_station_setup_block()
        _record_preflight_blocked(audit_path, not station_ok, not repo_ok)
        _record_run_audit(audit_path, mode, "BLOCKED", "PREFLIGHT_BLOCKED")
        _emit_jobs_moved(jobs_moved)
        return 0

    if not _acquire_lock(lock_dir):
        _record_run_audit(audit_path, mode, "BLOCKED", "LOCK_HELD")
        print("BLOCKED_BY_LOCK=1")
        _emit_jobs_moved(jobs_moved)
        return 0

    try:
        if not manifests:
            reason = "INBOX_MISSING" if not inbox_exists_before else "NO_JOBS"
            _record_run_audit(audit_path, mode, "NOOP", reason)
            _emit_jobs_moved(jobs_moved)
            return 0

        overall_result = "PASS"
        overall_reason = "COMPLETED"

        for manifest_path in manifests:
            manifest = _read_json(manifest_path)
            error = _validate_manifest(manifest)
            task_id = str(manifest.get("task_id", ""))
            patch_rel = manifest.get("patch_path", "")
            patch_path = (inbox_dir / patch_rel).resolve()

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
                if apply_mode:
                    _move_manifest(manifest_path, patch_path, failed_dir)
                    jobs_moved = True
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
                continue

            apply_class = _classify_patch_apply(patch_path, git_station_root, run_command)
            if apply_class == "APPLY_OK":
                _record_audit(
                    audit_path,
                    task_id=task_id,
                    mode=mode,
                    result="PASS",
                    command="APPLY_CLASSIFY",
                    exit_code=0,
                    apply_class=apply_class,
                )
                policy_decision = _policy_gate_decision(repo_root, manifest)
                if policy_decision == "BLOCK":
                    _record_audit(
                        audit_path,
                        task_id=task_id,
                        mode=mode,
                        result="BLOCKED",
                        command="POLICY_GATE",
                        exit_code=1,
                        reason="POLICY_GATE_BLOCKED",
                        policy_gate="BLOCKED",
                    )
                    overall_result = "BLOCKED"
                    overall_reason = "POLICY_GATE_BLOCKED"
                    _move_manifest(manifest_path, patch_path, failed_dir)
                    jobs_moved = True
                    continue
            elif apply_class == "ALREADY_APPLIED":
                _record_audit(
                    audit_path,
                    task_id=task_id,
                    mode=mode,
                    result="PASS",
                    command="APPLY_CLASSIFY",
                    exit_code=0,
                    apply_class=apply_class,
                    notes="NOOP_ALREADY_APPLIED",
                )
                _move_manifest(manifest_path, patch_path, applied_dir)
                jobs_moved = True
                continue
            elif apply_class == "ENV_BLOCKED":
                _record_audit(
                    audit_path,
                    task_id=task_id,
                    mode=mode,
                    result="BLOCKED",
                    command="APPLY_CLASSIFY",
                    exit_code=1,
                    reason="ENV_BLOCKED",
                    apply_class=apply_class,
                )
                overall_result = "BLOCKED"
                overall_reason = "APPLY_ENV_BLOCKED"
                _move_manifest(manifest_path, patch_path, failed_dir)
                jobs_moved = True
                continue
            else:
                _record_audit(
                    audit_path,
                    task_id=task_id,
                    mode=mode,
                    result="FAIL",
                    command="APPLY_CLASSIFY",
                    exit_code=1,
                    reason="CONFLICT",
                    apply_class=apply_class,
                )
                overall_result = "FAIL"
                overall_reason = "APPLY_CONFLICT"
                _move_manifest(manifest_path, patch_path, failed_dir)
                jobs_moved = True
                continue

            result = "PASS"
            for args in commands:
                command_str = _command_to_string(args)
                completed = run_command(args)
                exit_code = completed.returncode
                stderr = completed.stderr or ""
                if exit_code != 0 and _is_git_write_blocked(stderr):
                    result = "BLOCKED"
                    overall_result = "BLOCKED"
                    overall_reason = "APPLY_BLOCKED"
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
                    overall_result = "FAIL"
                    overall_reason = "APPLY_FAILED"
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
            jobs_moved = True
        _record_run_audit(audit_path, mode, overall_result, overall_reason)
    finally:
        _release_lock(lock_dir)

    _emit_jobs_moved(jobs_moved)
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

    return run_local_exec(artifacts_root, git_station_root, remote, apply_mode, Path.cwd())


if __name__ == "__main__":
    raise SystemExit(main())
