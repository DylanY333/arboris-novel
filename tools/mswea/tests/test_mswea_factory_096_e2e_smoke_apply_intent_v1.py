import json
from pathlib import Path
import subprocess
import sys


REPO_ROOT = Path(__file__).resolve().parents[3]
TOOL_094 = REPO_ROOT / "scripts" / "tools" / "mswea_factory_seal_request_from_codex_result_v1.py"
TOOL_057 = REPO_ROOT / "scripts" / "tools" / "mswea_factory_seal_request_consumer_v1.py"


def _write_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2), encoding="utf-8")


def _run_tool(tool_path: Path, args: list[str]) -> subprocess.CompletedProcess:
    assert tool_path.exists(), f"Missing tool: {tool_path}"
    return subprocess.run(
        [sys.executable, str(tool_path)] + args,
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
    )


def _load_single_json(path_glob: Path) -> dict:
    matches = list(path_glob.parent.glob(path_glob.name))
    assert len(matches) == 1, f"Expected one match for {path_glob}, got {matches}"
    return json.loads(matches[0].read_text(encoding="utf-8"))


def _list_repo_decision_files(repo_root: Path) -> list[str]:
    paths: list[str] = []
    for dirname in ("decision_inbox", "decision_outbox"):
        base = repo_root / dirname
        if base.exists():
            paths.extend(
                str(path.relative_to(repo_root))
                for path in base.rglob("*")
                if path.is_file()
            )
    return sorted(paths)


def test_mswea_factory_096_e2e_smoke_apply_intent_v1(tmp_path: Path) -> None:
    repo_inbox_before = (REPO_ROOT / "decision_inbox").exists()
    repo_outbox_before = (REPO_ROOT / "decision_outbox").exists()
    repo_decision_files_before = _list_repo_decision_files(REPO_ROOT)

    case_a_root = tmp_path / "case_a"
    case_a_task = "factory-096-apply-missing"
    case_a_diff = case_a_root / "artifacts" / "diffs" / f"{case_a_task}.patch"
    case_a_diff.parent.mkdir(parents=True, exist_ok=True)
    case_a_diff.write_text(
        "diff --git a/README.md b/README.md\n"
        "index 1111111..2222222 100644\n"
        "--- a/README.md\n"
        "+++ b/README.md\n"
        "@@ -1 +1 @@\n"
        "-old\n"
        "+new\n",
        encoding="utf-8",
    )
    _write_json(
        case_a_root
        / "decision_outbox"
        / "codex_results_pass"
        / f"{case_a_task}.result.json",
        {
            "job_id": "job-096-missing",
            "task_id": case_a_task,
            "apply_intent": True,
            "diff_path": str(case_a_diff),
            "task_guard": "./scripts/guards/mswea_factory_096_impl_001_v1_run_all.sh",
            "commit_message": "missing approval",
        },
    )

    result_a = _run_tool(TOOL_094, ["--factory-root", str(case_a_root)])
    assert result_a.returncode != 0

    conflict_payload = _load_single_json(
        case_a_root / "decision_inbox" / "conflicts" / "*" / "conflict_packet.json"
    )
    assert conflict_payload.get("schema_version") == "conflict_packet_v1"
    assert conflict_payload.get("request_id") == case_a_task
    assert conflict_payload.get("reason_code") == "approval_missing"
    assert "conflict_files" in conflict_payload

    ready_files = list(
        (case_a_root / "decision_inbox" / "seal_requests").glob("*.ready.json")
    )
    assert ready_files == []
    queued_files = list(
        (case_a_root / "decision_outbox" / "seal_queue").glob("*.queued.json")
    )
    assert queued_files == []

    case_b_root = tmp_path / "case_b"
    case_b_task = "factory-096-apply-approved"
    case_b_diff = case_b_root / "artifacts" / "diffs" / f"{case_b_task}.patch"
    case_b_diff.parent.mkdir(parents=True, exist_ok=True)
    case_b_diff.write_text(
        "diff --git a/docs/README.md b/docs/README.md\n"
        "index 3333333..4444444 100644\n"
        "--- a/docs/README.md\n"
        "+++ b/docs/README.md\n"
        "@@ -1 +1 @@\n"
        "-old\n"
        "+new\n",
        encoding="utf-8",
    )
    _write_json(
        case_b_root
        / "decision_outbox"
        / "codex_results_pass"
        / f"{case_b_task}.result.json",
        {
            "job_id": "job-096-approved",
            "task_id": case_b_task,
            "apply_intent": True,
            "diff_path": str(case_b_diff),
            "task_guard": "./scripts/guards/mswea_factory_096_impl_001_v1_run_all.sh",
            "commit_message": "approved",
        },
    )
    _write_json(
        case_b_root / "dashboards" / "approvals" / f"{case_b_task}.json",
        {
            "schema_version": "human_approval_packet_v1",
            "approval_id": case_b_task,
            "task_id": case_b_task,
            "status": "APPROVED",
            "summary": "smoke approval",
        },
    )

    result_b = _run_tool(TOOL_094, ["--factory-root", str(case_b_root)])
    assert result_b.returncode == 0

    ready_payload = _load_single_json(
        case_b_root / "decision_inbox" / "seal_requests" / "*.ready.json"
    )
    assert ready_payload.get("schema") == "factory_seal_request_v1"
    assert ready_payload.get("status") == "READY"

    result_057 = _run_tool(TOOL_057, ["--factory-root", str(case_b_root)])
    assert result_057.returncode == 0

    queued_payload = _load_single_json(
        case_b_root / "decision_outbox" / "seal_queue" / "*.queued.json"
    )
    assert queued_payload.get("status") == "QUEUED"

    assert (REPO_ROOT / "decision_inbox").exists() == repo_inbox_before
    assert (REPO_ROOT / "decision_outbox").exists() == repo_outbox_before
    assert _list_repo_decision_files(REPO_ROOT) == repo_decision_files_before
