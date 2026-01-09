import json
import os
from pathlib import Path
from typing import List

from scripts.tools import mswea_local_exec_v1


def _write_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")


def _read_audit(path: Path) -> List[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]


def _prepare_repo_root(path: Path) -> Path:
    repo_root = path / "repo"
    (repo_root / ".git").mkdir(parents=True, exist_ok=True)
    return repo_root


def _prepare_git_station(path: Path) -> Path:
    station_root = path / "station"
    (station_root / ".git").mkdir(parents=True, exist_ok=True)
    return station_root


def _write_policy_gate(repo_root: Path, source: str) -> None:
    gate_path = (
        repo_root
        / "tools"
        / "mswea"
        / "mswea_core"
        / "policy_gate"
        / "local_exec_gate_v1.py"
    )
    gate_path.parent.mkdir(parents=True, exist_ok=True)
    gate_path.write_text(source, encoding="utf-8")


def _make_manifest(inbox: Path, job_id: str) -> None:
    patch_path = inbox / f"{job_id}.patch"
    patch_path.write_text("diff --git a/file b/file\n", encoding="utf-8")
    manifest = {
        "id": job_id,
        "task_id": f"TASK-{job_id}",
        "patch_path": f"{job_id}.patch",
        "target_branch": "task/next",
        "merge_chain": False,
        "commit_message": "msg",
    }
    _write_json(inbox / f"{job_id}.json", manifest)


def test_local_exec_inbox_missing_noop(tmp_path: Path, capsys) -> None:
    artifacts_root = tmp_path / "artifacts"
    repo_root = _prepare_repo_root(tmp_path)
    station_root = _prepare_git_station(tmp_path)

    mswea_local_exec_v1.run_local_exec(
        artifacts_root,
        station_root,
        "origin",
        apply_mode=False,
        repo_root=repo_root,
        run_command=lambda _args: None,
    )

    output = capsys.readouterr().out
    assert "INBOX_EXISTS=0" in output
    assert "INBOX_JOBS_FOUND=0" in output
    assert "JOBS_MOVED=0" in output

    local_root = artifacts_root / "mswea" / "local_exec"
    assert (local_root / "inbox").exists()
    assert (local_root / "applied").exists()
    assert (local_root / "failed").exists()
    assert (local_root / "lock").exists()

    audit_path = local_root / "audit_v1.jsonl"
    entries = _read_audit(audit_path)
    assert entries[-1]["run_result"] == "NOOP"
    assert entries[-1]["reason"] in {"INBOX_MISSING", "NO_JOBS"}


def test_local_exec_inbox_empty_noop(tmp_path: Path, capsys) -> None:
    artifacts_root = tmp_path / "artifacts"
    inbox = artifacts_root / "mswea" / "local_exec" / "inbox"
    inbox.mkdir(parents=True, exist_ok=True)
    repo_root = _prepare_repo_root(tmp_path)
    station_root = _prepare_git_station(tmp_path)

    mswea_local_exec_v1.run_local_exec(
        artifacts_root,
        station_root,
        "origin",
        apply_mode=False,
        repo_root=repo_root,
        run_command=lambda _args: None,
    )

    output = capsys.readouterr().out
    assert "INBOX_EXISTS=1" in output
    assert "INBOX_JOBS_FOUND=0" in output
    assert "JOBS_MOVED=0" in output

    audit_path = artifacts_root / "mswea" / "local_exec" / "audit_v1.jsonl"
    entries = _read_audit(audit_path)
    assert entries[-1]["run_result"] == "NOOP"
    assert entries[-1]["reason"] == "NO_JOBS"


def test_local_exec_dry_run_keeps_jobs(tmp_path: Path, capsys) -> None:
    artifacts_root = tmp_path / "artifacts"
    inbox = artifacts_root / "mswea" / "local_exec" / "inbox"
    inbox.mkdir(parents=True, exist_ok=True)
    _make_manifest(inbox, "job-1")

    repo_root = _prepare_repo_root(tmp_path)
    station_root = _prepare_git_station(tmp_path)

    mswea_local_exec_v1.run_local_exec(
        artifacts_root,
        station_root,
        "origin",
        apply_mode=False,
        repo_root=repo_root,
        run_command=lambda _args: None,
    )

    output = capsys.readouterr().out
    assert "JOBS_MOVED=0" in output
    assert (inbox / "job-1.json").exists()
    assert (inbox / "job-1.patch").exists()

    audit_path = artifacts_root / "mswea" / "local_exec" / "audit_v1.jsonl"
    entries = _read_audit(audit_path)
    assert entries[-1]["run_result"] == "PASS"
    assert entries[-1]["reason"] == "COMPLETED"


def test_local_exec_apply_success_moves_to_applied(tmp_path: Path, monkeypatch, capsys) -> None:
    artifacts_root = tmp_path / "artifacts"
    inbox = artifacts_root / "mswea" / "local_exec" / "inbox"
    inbox.mkdir(parents=True, exist_ok=True)
    _make_manifest(inbox, "job-2")

    repo_root = _prepare_repo_root(tmp_path)
    station_root = _prepare_git_station(tmp_path)
    monkeypatch.setenv("GIT_STATION_ROOT", str(station_root))

    class Result:
        def __init__(self):
            self.returncode = 0
            self.stderr = ""

    def _run_command(_args):
        return Result()

    mswea_local_exec_v1.run_local_exec(
        artifacts_root,
        station_root,
        "origin",
        apply_mode=True,
        repo_root=repo_root,
        run_command=_run_command,
    )

    output = capsys.readouterr().out
    assert "JOBS_MOVED=1" in output
    applied_dir = artifacts_root / "mswea" / "local_exec" / "applied"
    assert (applied_dir / "job-2.json").exists()
    assert (applied_dir / "job-2.patch").exists()

    audit_path = artifacts_root / "mswea" / "local_exec" / "audit_v1.jsonl"
    entries = _read_audit(audit_path)
    assert any(entry.get("apply_class") == "APPLY_OK" for entry in entries)
    assert entries[-1]["run_result"] == "PASS"


def test_local_exec_apply_failure_moves_to_failed(tmp_path: Path, monkeypatch) -> None:
    artifacts_root = tmp_path / "artifacts"
    inbox = artifacts_root / "mswea" / "local_exec" / "inbox"
    inbox.mkdir(parents=True, exist_ok=True)
    _make_manifest(inbox, "job-3")

    repo_root = _prepare_repo_root(tmp_path)
    station_root = _prepare_git_station(tmp_path)
    monkeypatch.setenv("GIT_STATION_ROOT", str(station_root))

    class Result:
        def __init__(self, returncode: int, stderr: str = ""):
            self.returncode = returncode
            self.stderr = stderr

    def _run_command(args):
        if "--check" in args:
            return Result(0)
        return Result(1, "apply failed")

    mswea_local_exec_v1.run_local_exec(
        artifacts_root,
        station_root,
        "origin",
        apply_mode=True,
        repo_root=repo_root,
        run_command=_run_command,
    )

    failed_dir = artifacts_root / "mswea" / "local_exec" / "failed"
    assert (failed_dir / "job-3.json").exists()
    assert (failed_dir / "job-3.patch").exists()

    audit_path = artifacts_root / "mswea" / "local_exec" / "audit_v1.jsonl"
    entries = _read_audit(audit_path)
    assert entries[-1]["run_result"] == "FAIL"


def test_local_exec_apply_already_applied_moves_to_applied(tmp_path: Path, monkeypatch) -> None:
    artifacts_root = tmp_path / "artifacts"
    inbox = artifacts_root / "mswea" / "local_exec" / "inbox"
    inbox.mkdir(parents=True, exist_ok=True)
    _make_manifest(inbox, "job-4")

    repo_root = _prepare_repo_root(tmp_path)
    station_root = _prepare_git_station(tmp_path)
    monkeypatch.setenv("GIT_STATION_ROOT", str(station_root))

    class Result:
        def __init__(self, returncode: int, stderr: str = ""):
            self.returncode = returncode
            self.stderr = stderr

    def _run_command(args):
        if "--check" in args and "-R" not in args:
            return Result(1, "apply failed")
        if "--check" in args and "-R" in args:
            return Result(0)
        return Result(1, "should not run apply commands")

    mswea_local_exec_v1.run_local_exec(
        artifacts_root,
        station_root,
        "origin",
        apply_mode=True,
        repo_root=repo_root,
        run_command=_run_command,
    )

    applied_dir = artifacts_root / "mswea" / "local_exec" / "applied"
    assert (applied_dir / "job-4.json").exists()
    assert (applied_dir / "job-4.patch").exists()

    audit_path = artifacts_root / "mswea" / "local_exec" / "audit_v1.jsonl"
    entries = _read_audit(audit_path)
    assert any(entry.get("apply_class") == "ALREADY_APPLIED" for entry in entries)
    assert entries[-1]["run_result"] == "PASS"


def test_local_exec_apply_env_blocked_moves_to_failed(tmp_path: Path, monkeypatch) -> None:
    artifacts_root = tmp_path / "artifacts"
    inbox = artifacts_root / "mswea" / "local_exec" / "inbox"
    inbox.mkdir(parents=True, exist_ok=True)
    _make_manifest(inbox, "job-5")

    repo_root = _prepare_repo_root(tmp_path)
    station_root = _prepare_git_station(tmp_path)
    monkeypatch.setenv("GIT_STATION_ROOT", str(station_root))

    class Result:
        def __init__(self, returncode: int, stderr: str = ""):
            self.returncode = returncode
            self.stderr = stderr

    def _run_command(_args):
        return Result(1, "Permission denied")

    mswea_local_exec_v1.run_local_exec(
        artifacts_root,
        station_root,
        "origin",
        apply_mode=True,
        repo_root=repo_root,
        run_command=_run_command,
    )

    failed_dir = artifacts_root / "mswea" / "local_exec" / "failed"
    assert (failed_dir / "job-5.json").exists()
    assert (failed_dir / "job-5.patch").exists()

    audit_path = artifacts_root / "mswea" / "local_exec" / "audit_v1.jsonl"
    entries = _read_audit(audit_path)
    assert any(entry.get("apply_class") == "ENV_BLOCKED" for entry in entries)
    assert entries[-1]["run_result"] == "BLOCKED"


def test_local_exec_policy_gate_blocks_apply(tmp_path: Path, monkeypatch) -> None:
    artifacts_root = tmp_path / "artifacts"
    inbox = artifacts_root / "mswea" / "local_exec" / "inbox"
    inbox.mkdir(parents=True, exist_ok=True)
    _make_manifest(inbox, "job-6")

    repo_root = _prepare_repo_root(tmp_path)
    station_root = _prepare_git_station(tmp_path)
    monkeypatch.setenv("GIT_STATION_ROOT", str(station_root))
    _write_policy_gate(repo_root, "def policy_gate_allow(manifest):\n    return False\n")

    class Result:
        def __init__(self, returncode: int, stderr: str = ""):
            self.returncode = returncode
            self.stderr = stderr

    calls = []

    def _run_command(args):
        calls.append(args)
        return Result(0)

    mswea_local_exec_v1.run_local_exec(
        artifacts_root,
        station_root,
        "origin",
        apply_mode=True,
        repo_root=repo_root,
        run_command=_run_command,
    )

    assert all("--check" in args for args in calls)
    failed_dir = artifacts_root / "mswea" / "local_exec" / "failed"
    assert (failed_dir / "job-6.json").exists()
    assert (failed_dir / "job-6.patch").exists()

    audit_path = artifacts_root / "mswea" / "local_exec" / "audit_v1.jsonl"
    entries = _read_audit(audit_path)
    assert any(entry.get("policy_gate") == "BLOCKED" for entry in entries)
    assert entries[-1]["run_result"] == "BLOCKED"


def test_local_exec_policy_gate_allows_apply(tmp_path: Path, monkeypatch) -> None:
    artifacts_root = tmp_path / "artifacts"
    inbox = artifacts_root / "mswea" / "local_exec" / "inbox"
    inbox.mkdir(parents=True, exist_ok=True)
    _make_manifest(inbox, "job-7")

    repo_root = _prepare_repo_root(tmp_path)
    station_root = _prepare_git_station(tmp_path)
    monkeypatch.setenv("GIT_STATION_ROOT", str(station_root))
    _write_policy_gate(repo_root, "def policy_gate_allow(manifest):\n    return True\n")

    class Result:
        def __init__(self, returncode: int, stderr: str = ""):
            self.returncode = returncode
            self.stderr = stderr

    def _run_command(_args):
        return Result(0)

    mswea_local_exec_v1.run_local_exec(
        artifacts_root,
        station_root,
        "origin",
        apply_mode=True,
        repo_root=repo_root,
        run_command=_run_command,
    )

    applied_dir = artifacts_root / "mswea" / "local_exec" / "applied"
    assert (applied_dir / "job-7.json").exists()
    assert (applied_dir / "job-7.patch").exists()
