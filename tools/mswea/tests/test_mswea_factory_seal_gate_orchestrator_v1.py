import importlib.util
import json
import sys
from pathlib import Path


def _load_module():
    path = Path("scripts/tools/mswea_factory_seal_gate_orchestrator_v1.py")
    spec = importlib.util.spec_from_file_location(
        "mswea_factory_seal_gate_orchestrator_v1", path
    )
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def _write_ready(factory_root: Path, payload: dict) -> Path:
    requests_dir = factory_root / "decision_inbox" / "seal_requests"
    requests_dir.mkdir(parents=True, exist_ok=True)
    path = requests_dir / f"{payload['request_id']}.ready.json"
    path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    return path


def _base_payload(request_id: str, git_station_root: Path, guards=None) -> dict:
    return {
        "schema": "factory_seal_request_v1",
        "request_id": request_id,
        "repo": "arboris-novel-v1.1.0-enhanced",
        "git_station_root": str(git_station_root),
        "source_branch": "task/next",
        "merge_chain": ["ci/finalized", "main"],
        "tag": {"name": "mswea-factory-v2.4", "message": "seal"},
        "guards": guards or [],
    }


def _write_apply_window(factory_root: Path, status: str, git_station_root: Path, apply_window="1") -> None:
    dashboards = factory_root / "dashboards"
    dashboards.mkdir(parents=True, exist_ok=True)
    payload = {
        "schema_version": "apply_window_plan_v2",
        "generated_at": "2025-01-01T00:00:00Z",
        "project_id": "demo",
        "apply_window": apply_window,
        "station_allowlist": [],
        "stations_targeted": [{"station_id": "default", "git_station_root": str(git_station_root)}],
        "status": status,
        "reason": "test",
    }
    (dashboards / "apply_window_plan_v2.json").write_text(
        json.dumps(payload, indent=2) + "\n", encoding="utf-8"
    )


def _write_approval(factory_root: Path, request_id: str, approve: bool) -> None:
    approvals = factory_root / "dashboards" / "approvals"
    approvals.mkdir(parents=True, exist_ok=True)
    payload = {"approval_id": request_id, "approve": approve, "status": "APPROVED" if approve else "REJECTED"}
    (approvals / f"{request_id}.json").write_text(
        json.dumps(payload, indent=2) + "\n", encoding="utf-8"
    )


def test_gate_ready_happy_path(tmp_path: Path) -> None:
    module = _load_module()
    factory_root = tmp_path / "factory"
    factory_root.mkdir()
    git_station_root = tmp_path / "station"
    git_station_root.mkdir()

    _write_apply_window(factory_root, status="READY", git_station_root=git_station_root)
    _write_approval(factory_root, "REQ-READY", approve=True)
    _write_ready(factory_root, _base_payload("REQ-READY", git_station_root))

    result = module.main(["--factory-root", str(factory_root)])
    assert result == 0

    state_path = factory_root / "decision_inbox" / "seal_state" / "REQ-READY.json"
    state = json.loads(state_path.read_text(encoding="utf-8"))
    assert state["state"] == "READY"
    queue_path = factory_root / "decision_inbox" / "seal_queue" / "REQ-READY.json"
    assert queue_path.exists()


def test_gate_wait_window_closed(tmp_path: Path) -> None:
    module = _load_module()
    factory_root = tmp_path / "factory"
    factory_root.mkdir()
    git_station_root = tmp_path / "station"
    git_station_root.mkdir()

    _write_apply_window(factory_root, status="BLOCKED", git_station_root=git_station_root, apply_window="0")
    _write_approval(factory_root, "REQ-WAIT", approve=True)
    _write_ready(factory_root, _base_payload("REQ-WAIT", git_station_root))

    module.main(["--factory-root", str(factory_root)])
    state_path = factory_root / "decision_inbox" / "seal_state" / "REQ-WAIT.json"
    state = json.loads(state_path.read_text(encoding="utf-8"))
    assert state["state"] == "WAIT"
    assert "next_check_at" in state


def test_gate_wait_missing_approval(tmp_path: Path) -> None:
    module = _load_module()
    factory_root = tmp_path / "factory"
    factory_root.mkdir()
    git_station_root = tmp_path / "station"
    git_station_root.mkdir()

    _write_apply_window(factory_root, status="READY", git_station_root=git_station_root)
    _write_ready(factory_root, _base_payload("REQ-NO-APPROVAL", git_station_root))

    module.main(["--factory-root", str(factory_root)])
    state_path = factory_root / "decision_inbox" / "seal_state" / "REQ-NO-APPROVAL.json"
    state = json.loads(state_path.read_text(encoding="utf-8"))
    assert state["state"] == "WAIT"


def test_gate_reject_on_approval_false(tmp_path: Path) -> None:
    module = _load_module()
    factory_root = tmp_path / "factory"
    factory_root.mkdir()
    git_station_root = tmp_path / "station"
    git_station_root.mkdir()

    _write_apply_window(factory_root, status="READY", git_station_root=git_station_root)
    _write_approval(factory_root, "REQ-REJECT", approve=False)
    _write_ready(factory_root, _base_payload("REQ-REJECT", git_station_root))

    module.main(["--factory-root", str(factory_root)])
    state_path = factory_root / "decision_inbox" / "seal_state" / "REQ-REJECT.json"
    state = json.loads(state_path.read_text(encoding="utf-8"))
    assert state["state"] == "REJECT"
    rejected_path = factory_root / "decision_inbox" / "seal_rejected" / "REQ-REJECT.json"
    assert rejected_path.exists()


def test_gate_wait_guard_fail(tmp_path: Path) -> None:
    module = _load_module()
    factory_root = tmp_path / "factory"
    factory_root.mkdir()
    git_station_root = tmp_path / "station"
    git_station_root.mkdir()

    guard_path = tmp_path / "guard_fail.sh"
    guard_path.write_text("#!/usr/bin/env bash\nexit 1\n", encoding="utf-8")

    _write_apply_window(factory_root, status="READY", git_station_root=git_station_root)
    _write_approval(factory_root, "REQ-GUARD", approve=True)
    _write_ready(factory_root, _base_payload("REQ-GUARD", git_station_root, guards=[str(guard_path)]))

    module.main(["--factory-root", str(factory_root)])
    state_path = factory_root / "decision_inbox" / "seal_state" / "REQ-GUARD.json"
    state = json.loads(state_path.read_text(encoding="utf-8"))
    assert state["state"] == "WAIT"


def test_gate_done_idempotent(tmp_path: Path) -> None:
    module = _load_module()
    factory_root = tmp_path / "factory"
    factory_root.mkdir()
    git_station_root = tmp_path / "station"
    git_station_root.mkdir()

    done_dir = factory_root / "decision_inbox" / "seal_done"
    done_dir.mkdir(parents=True, exist_ok=True)
    (done_dir / "REQ-DONE.json").write_text("{}", encoding="utf-8")

    _write_ready(factory_root, _base_payload("REQ-DONE", git_station_root))

    module.main(["--factory-root", str(factory_root)])
    state_path = factory_root / "decision_inbox" / "seal_state" / "REQ-DONE.json"
    state = json.loads(state_path.read_text(encoding="utf-8"))
    assert state["state"] == "DONE"
