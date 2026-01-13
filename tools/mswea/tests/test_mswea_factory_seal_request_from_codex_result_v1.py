import json
import subprocess
from pathlib import Path


def _run(cmd: list[str], cwd: Path) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, cwd=str(cwd), capture_output=True, text=True, check=False)


def _repo_root() -> Path:
    here = Path(__file__).resolve()
    for parent in [here] + list(here.parents):
        if (parent / "AGENTS.md").exists() and (parent / "scripts" / "guards").exists():
            return parent
    raise RuntimeError("repo root not found")


def _write_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def test_seal_request_from_result_apply(tmp_path: Path) -> None:
    repo_root = _repo_root()
    script_path = repo_root / "scripts" / "tools" / "mswea_factory_seal_request_from_codex_result_v1.py"

    factory_root = tmp_path / "factory"
    approvals_dir = factory_root / "dashboards" / "approvals"
    approvals_dir.mkdir(parents=True, exist_ok=True)

    task_id = "FACTORY-094-IMPL-001"
    approval_payload = {
        "schema_version": "human_approval_packet_v1",
        "approval_id": task_id,
        "task_id": task_id,
        "descriptor_id": "codex-result",
        "risk_level": "LOW",
        "summary": "Unit test approval",
        "status": "APPROVED",
        "reason": "OK",
    }
    _write_json(approvals_dir / f"{task_id}.json", approval_payload)

    diff_path = factory_root / "artifacts" / "diffs" / "codex_ready.patch"
    diff_path.parent.mkdir(parents=True, exist_ok=True)
    diff_path.write_text(
        "diff --git a/artifacts/tmp/codex_result_tests/codex_ready.txt b/artifacts/tmp/codex_result_tests/codex_ready.txt\n"
        "new file mode 100644\n"
        "index 0000000..1111111\n"
        "--- /dev/null\n"
        "+++ b/artifacts/tmp/codex_result_tests/codex_ready.txt\n"
        "@@ -0,0 +1 @@\n"
        "+hello\n",
        encoding="utf-8",
    )

    result_path = factory_root / "decision_outbox" / "codex_results_pass" / "job-apply.result.json"
    _write_json(
        result_path,
        {
            "job_id": "job-apply",
            "task_id": task_id,
            "diff_path": str(diff_path),
            "task_guard": "./scripts/guards/mswea_factory_094_impl_001_v1_run_all.sh",
            "apply_intent": True,
            "commit_message": "Apply codex result",
        },
    )

    result = _run(
        ["python3", str(script_path), "--factory-root", str(factory_root)],
        repo_root,
    )

    ready_path = factory_root / "decision_inbox" / "seal_requests" / f"{task_id}.ready.json"
    assert result.returncode == 0
    assert ready_path.exists()

    ready_payload = json.loads(ready_path.read_text(encoding="utf-8"))
    assert ready_payload["schema"] == "factory_seal_request_v1"
    assert ready_payload["request_id"] == task_id
    assert ready_payload["status"] == "READY"
    assert ready_payload["merge_chain"] == ["ci/finalized", "main"]
    assert "./scripts/guards/mswea_gov_preflight_entry_v1_run_all.sh" in ready_payload["guards"]
    assert "./scripts/guards/mswea_factory_094_impl_001_v1_run_all.sh" in ready_payload["guards"]
    assert "apply_window" in ready_payload
    assert "start" in ready_payload["apply_window"]
    assert "end" in ready_payload["apply_window"]
    assert ready_payload["approvals"][0]["approved"] is True
    assert ready_payload["source_refs"][0]["path"] == str(diff_path)


def test_seal_request_missing_approval(tmp_path: Path) -> None:
    repo_root = _repo_root()
    script_path = repo_root / "scripts" / "tools" / "mswea_factory_seal_request_from_codex_result_v1.py"

    factory_root = tmp_path / "factory"
    task_id = "FACTORY-094-IMPL-001"

    diff_path = factory_root / "artifacts" / "diffs" / "codex_missing_approval.patch"
    diff_path.parent.mkdir(parents=True, exist_ok=True)
    diff_path.write_text(
        "diff --git a/README.md b/README.md\n"
        "index 1111111..2222222 100644\n"
        "--- a/README.md\n"
        "+++ b/README.md\n"
        "@@ -1 +1 @@\n"
        "-old\n"
        "+new\n",
        encoding="utf-8",
    )

    result_path = factory_root / "decision_outbox" / "codex_results_pass" / "job-missing.result.json"
    _write_json(
        result_path,
        {
            "job_id": "job-missing",
            "task_id": task_id,
            "diff_path": str(diff_path),
            "task_guard": "./scripts/guards/mswea_factory_094_impl_001_v1_run_all.sh",
            "apply_intent": True,
            "commit_message": "Apply codex result",
        },
    )

    result = _run(
        ["python3", str(script_path), "--factory-root", str(factory_root)],
        repo_root,
    )

    ready_path = factory_root / "decision_inbox" / "seal_requests" / f"{task_id}.ready.json"
    conflict_path = factory_root / "decision_inbox" / "conflicts" / task_id / "conflict_packet.json"
    assert result.returncode != 0
    assert not ready_path.exists()
    assert conflict_path.exists()

    conflict_payload = json.loads(conflict_path.read_text(encoding="utf-8"))
    assert conflict_payload["reason_code"] == "approval_missing"
    assert conflict_payload["request_id"] == task_id
def test_seal_request_missing_diff_path(tmp_path: Path) -> None:
    repo_root = _repo_root()
    script_path = repo_root / "scripts" / "tools" / "mswea_factory_seal_request_from_codex_result_v1.py"

    factory_root = tmp_path / "factory"
    task_id = "FACTORY-094-IMPL-001"

    result_path = factory_root / "decision_outbox" / "codex_results_pass" / "job-missing-diff.result.json"
    _write_json(
        result_path,
        {
            "job_id": "job-missing-diff",
            "task_id": task_id,
            "task_guard": "./scripts/guards/mswea_factory_094_impl_001_v1_run_all.sh",
            "apply_intent": True,
            "commit_message": "Apply codex result",
        },
    )

    result = _run(
        ["python3", str(script_path), "--factory-root", str(factory_root)],
        repo_root,
    )

    ready_path = factory_root / "decision_inbox" / "seal_requests" / f"{task_id}.ready.json"
    conflict_path = factory_root / "decision_inbox" / "conflicts" / task_id / "conflict_packet.json"
    assert result.returncode != 0
    assert not ready_path.exists()
    assert conflict_path.exists()

    conflict_payload = json.loads(conflict_path.read_text(encoding="utf-8"))
    assert conflict_payload["reason_code"] == "diff_missing"
