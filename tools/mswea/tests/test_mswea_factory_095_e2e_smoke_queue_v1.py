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


def _run_tool(tool_path: Path, args: list[str]) -> None:
    assert tool_path.exists(), f"Missing tool: {tool_path}"
    result = subprocess.run(
        [sys.executable, str(tool_path)] + args,
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        raise AssertionError(
            "Tool failed.\n"
            f"tool={tool_path}\n"
            f"stdout={result.stdout}\n"
            f"stderr={result.stderr}"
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


def test_mswea_factory_095_e2e_smoke_queue_v1(tmp_path: Path) -> None:
    factory_root = tmp_path / "factory_root"
    task_id = "factory-095-smoke"

    diff_path = factory_root / "artifacts" / "diffs" / f"{task_id}.patch"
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

    _write_json(
        factory_root / "dashboards" / "approvals" / f"{task_id}.json",
        {
            "schema_version": "human_approval_packet_v1",
            "approval_id": task_id,
            "task_id": task_id,
            "status": "APPROVED",
            "summary": "smoke approval",
        },
    )

    codex_result_path = (
        factory_root
        / "decision_outbox"
        / "codex_results_pass"
        / f"{task_id}.result.json"
    )
    _write_json(
        codex_result_path,
        {
            "job_id": "job-095-smoke",
            "task_id": task_id,
            "diff_path": str(diff_path),
            "task_guard": "./scripts/guards/mswea_factory_095_impl_001_v1_run_all.sh",
            "apply_intent": True,
            "commit_message": "smoke approval",
        },
    )

    repo_inbox_before = (REPO_ROOT / "decision_inbox").exists()
    repo_outbox_before = (REPO_ROOT / "decision_outbox").exists()
    repo_decision_files_before = _list_repo_decision_files(REPO_ROOT)

    _run_tool(TOOL_094, ["--factory-root", str(factory_root)])

    ready_payload = _load_single_json(
        factory_root / "decision_inbox" / "seal_requests" / "*.ready.json"
    )
    assert ready_payload.get("schema") == "factory_seal_request_v1"
    assert ready_payload.get("status") == "READY"

    _run_tool(TOOL_057, ["--factory-root", str(factory_root)])

    queued_payload = _load_single_json(
        factory_root / "decision_outbox" / "seal_queue" / "*.queued.json"
    )
    assert queued_payload.get("status") == "QUEUED"

    assert (REPO_ROOT / "decision_inbox").exists() == repo_inbox_before
    assert (REPO_ROOT / "decision_outbox").exists() == repo_outbox_before
    assert _list_repo_decision_files(REPO_ROOT) == repo_decision_files_before
