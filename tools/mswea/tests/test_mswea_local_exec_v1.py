import json
from pathlib import Path
from typing import List

from scripts.tools import mswea_local_exec_v1


def _write_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")


def _read_audit(path: Path) -> List[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]


def test_local_exec_dry_run_no_subprocess(tmp_path: Path) -> None:
    artifacts_root = tmp_path / "artifacts"
    inbox = artifacts_root / "mswea" / "local_exec" / "inbox"
    inbox.mkdir(parents=True, exist_ok=True)
    patch_path = inbox / "job-1.patch"
    patch_path.write_text("diff --git a/file b/file\n", encoding="utf-8")

    manifest = {
        "id": "job-1",
        "task_id": "TASK-1",
        "patch_path": "job-1.patch",
        "target_branch": "task/next",
        "merge_chain": False,
        "commit_message": "msg",
    }
    _write_json(inbox / "job-1.json", manifest)

    calls: List[List[str]] = []

    def _run_command(args):
        calls.append(args)
        raise AssertionError("run_command should not be called in DRY_RUN")

    result = mswea_local_exec_v1.run_local_exec(
        artifacts_root,
        tmp_path / "gitstation",
        "origin",
        apply_mode=False,
        run_command=_run_command,
    )

    assert result == 0
    assert calls == []

    audit_path = artifacts_root / "mswea" / "local_exec" / "audit_v1.jsonl"
    assert audit_path.exists()
    entries = _read_audit(audit_path)
    assert entries
    assert entries[0]["mode"] == "DRY_RUN"

    applied_dir = artifacts_root / "mswea" / "local_exec" / "applied"
    assert (applied_dir / "job-1.json").exists()
    assert (applied_dir / "job-1.patch").exists()


def test_local_exec_apply_runs_commands(tmp_path: Path) -> None:
    artifacts_root = tmp_path / "artifacts"
    inbox = artifacts_root / "mswea" / "local_exec" / "inbox"
    inbox.mkdir(parents=True, exist_ok=True)
    patch_path = inbox / "job-2.patch"
    patch_path.write_text("diff --git a/file b/file\n", encoding="utf-8")

    manifest = {
        "id": "job-2",
        "task_id": "TASK-2",
        "patch_path": "job-2.patch",
        "target_branch": "task/next",
        "merge_chain": False,
        "commit_message": "msg",
    }
    _write_json(inbox / "job-2.json", manifest)

    calls: List[List[str]] = []

    class Result:
        def __init__(self):
            self.returncode = 0
            self.stderr = ""

    def _run_command(args):
        calls.append(args)
        return Result()

    mswea_local_exec_v1.run_local_exec(
        artifacts_root,
        tmp_path / "gitstation",
        "origin",
        apply_mode=True,
        run_command=_run_command,
    )

    assert calls[0][:4] == ["git", "-C", str(tmp_path / "gitstation"), "checkout"]
    assert calls[1][3] == "apply"
    assert calls[2][3] == "commit"
    assert calls[-1][3] == "push"

    audit_path = artifacts_root / "mswea" / "local_exec" / "audit_v1.jsonl"
    entries = _read_audit(audit_path)
    assert entries[-1]["result"] == "PASS"


def test_local_exec_lock_blocks(tmp_path: Path) -> None:
    artifacts_root = tmp_path / "artifacts"
    lock_dir = artifacts_root / "mswea" / "local_exec" / "lock"
    lock_dir.mkdir(parents=True)

    calls: List[List[str]] = []

    def _run_command(args):
        calls.append(args)
        return None

    result = mswea_local_exec_v1.run_local_exec(
        artifacts_root,
        tmp_path / "gitstation",
        "origin",
        apply_mode=False,
        run_command=_run_command,
    )

    assert result == 0
    assert calls == []

    audit_path = artifacts_root / "mswea" / "local_exec" / "audit_v1.jsonl"
    entries = _read_audit(audit_path)
    assert entries[-1]["result"] == "BLOCKED"
