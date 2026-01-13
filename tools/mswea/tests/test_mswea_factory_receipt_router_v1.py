import json
import subprocess
from pathlib import Path


def _run(cmd: list[str], cwd: Path) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, cwd=str(cwd), capture_output=True, text=True, check=False)


def _repo_root() -> Path:
    here = Path(__file__).resolve()
    for parent in [here] + list(here.parents):
        if (parent / "scripts" / "tools").exists() and (parent / "AGENTS.md").exists():
            return parent
    raise RuntimeError("repo root not found")


def test_receipt_router_success_writes_dashboard(tmp_path: Path) -> None:
    factory_root = tmp_path / "factory"
    factory_root.mkdir()

    tool_path = _repo_root() / "scripts" / "tools" / "mswea_factory_receipt_router_v1.py"
    result = _run(
        [
            "python3",
            str(tool_path),
            "--factory-root",
            str(factory_root),
            "--task-id",
            "FACTORY-076-IMPL-001",
            "--status",
            "success",
        ],
        tmp_path,
    )

    assert result.returncode == 0
    dashboard = factory_root / "dashboards" / "receipt_router_v1.jsonl"
    assert dashboard.exists()
    assert "RESULT=PASS" in result.stdout


def test_receipt_router_fail_writes_receipt(tmp_path: Path) -> None:
    factory_root = tmp_path / "factory"
    factory_root.mkdir()

    tool_path = _repo_root() / "scripts" / "tools" / "mswea_factory_receipt_router_v1.py"
    result = _run(
        [
            "python3",
            str(tool_path),
            "--factory-root",
            str(factory_root),
            "--task-id",
            "FACTORY-076-IMPL-001",
            "--status",
            "fail",
            "--reason-code",
            "GUARD_FAIL",
            "--no-dashboards",
        ],
        tmp_path,
    )

    assert result.returncode == 0
    receipt = factory_root / "decision_outbox" / "receipts" / "FACTORY-076-IMPL-001.receipt.json"
    payload = json.loads(receipt.read_text(encoding="utf-8"))
    assert payload["RECEIPT_KIND"] == "FAIL_ONLY"
    assert payload["TASK_ID"] == "FACTORY-076-IMPL-001"
    assert payload["REASON_CODE"] == "GUARD_FAIL"
