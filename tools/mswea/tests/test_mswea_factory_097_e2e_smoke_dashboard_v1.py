import json
from pathlib import Path
import subprocess
import sys


REPO_ROOT = Path(__file__).resolve().parents[3]
TOOL_058 = REPO_ROOT / "scripts" / "tools" / "mswea_factory_seal_feedback_v2.py"


def _write_jsonl(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = "\n".join(json.dumps(row) for row in rows) + "\n"
    path.write_text(payload, encoding="utf-8")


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


def test_mswea_factory_097_e2e_smoke_dashboard_v1(tmp_path: Path) -> None:
    repo_inbox_before = (REPO_ROOT / "decision_inbox").exists()
    repo_outbox_before = (REPO_ROOT / "decision_outbox").exists()
    repo_decision_files_before = _list_repo_decision_files(REPO_ROOT)

    factory_root = tmp_path / "factory_root"
    dashboards_dir = factory_root / "dashboards"

    _write_jsonl(
        dashboards_dir / "seal_consumer_v1.jsonl",
        [
            {
                "schema_version": "seal_consumer_v1",
                "task_id": "factory-097-dashboard",
                "status": "QUEUED",
            }
        ],
    )
    _write_jsonl(
        dashboards_dir / "seal_exec_v1.jsonl",
        [
            {
                "schema_version": "seal_exec_v1",
                "task_id": "factory-097-dashboard",
                "status": "DONE",
            }
        ],
    )

    _run_tool(TOOL_058, ["--factory-root", str(factory_root)])

    md_path = dashboards_dir / "factory_dashboard_v3.md"
    json_path = dashboards_dir / "factory_dashboard_v3.json"
    assert md_path.exists()
    assert json_path.exists()

    md_text = md_path.read_text(encoding="utf-8")
    for marker in (
        "SECTION=SEAL_QUEUE",
        "SECTION=SEAL_EXEC",
        "SECTION=REJECTED",
        "SECTION=FAILED",
        "SECTION=DONE",
    ):
        assert marker in md_text

    assert (REPO_ROOT / "decision_inbox").exists() == repo_inbox_before
    assert (REPO_ROOT / "decision_outbox").exists() == repo_outbox_before
    assert _list_repo_decision_files(REPO_ROOT) == repo_decision_files_before
