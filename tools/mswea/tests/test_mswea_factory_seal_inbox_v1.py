import importlib.util
import json
import sys
from pathlib import Path


def _load_module():
    path = Path("scripts/tools/mswea_factory_seal_inbox_v1.py")
    spec = importlib.util.spec_from_file_location("mswea_factory_seal_inbox_v1", path)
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


def _base_payload(request_id: str, git_station_root: Path) -> dict:
    return {
        "schema": "factory_seal_request_v1",
        "request_id": request_id,
        "repo": "arboris-novel-v1.1.0-enhanced",
        "git_station_root": str(git_station_root),
        "source_branch": "task/next",
        "merge_chain": ["ci/finalized", "main"],
        "tag": {"name": "mswea-factory-v2.4", "message": "seal"},
        "guards": [],
    }


def test_seal_inbox_queues_valid_request(tmp_path: Path) -> None:
    module = _load_module()
    factory_root = tmp_path / "factory"
    factory_root.mkdir()
    payload = _base_payload("REQ-001", tmp_path / "station")
    ready_path = _write_ready(factory_root, payload)

    result = module.main(["--factory-root", str(factory_root)])
    assert result == 0
    assert not ready_path.exists()

    queue_path = factory_root / "decision_inbox" / "seal_queue" / "REQ-001.json"
    assert queue_path.exists()

    dashboard_path = factory_root / "dashboards" / "seal_inbox_v1.jsonl"
    audit_path = factory_root / "artifacts" / "audit" / "seal_inbox_audit_v1.jsonl"
    assert dashboard_path.exists()
    assert audit_path.exists()
    last_entry = json.loads(dashboard_path.read_text(encoding="utf-8").splitlines()[-1])
    assert last_entry["status"] == "QUEUED"


def test_seal_inbox_rejects_invalid_request(tmp_path: Path) -> None:
    module = _load_module()
    factory_root = tmp_path / "factory"
    factory_root.mkdir()
    payload = _base_payload("REQ-002", tmp_path / "station")
    payload.pop("guards")
    _write_ready(factory_root, payload)

    result = module.main(["--factory-root", str(factory_root)])
    assert result == 0

    rejected_path = factory_root / "decision_inbox" / "seal_rejected" / "REQ-002.json"
    assert rejected_path.exists()

    dashboard_path = factory_root / "dashboards" / "seal_inbox_v1.jsonl"
    last_entry = json.loads(dashboard_path.read_text(encoding="utf-8").splitlines()[-1])
    assert last_entry["status"] == "REJECTED"


def test_seal_inbox_skips_idempotent_request(tmp_path: Path) -> None:
    module = _load_module()
    factory_root = tmp_path / "factory"
    factory_root.mkdir()

    done_dir = factory_root / "decision_inbox" / "seal_done"
    done_dir.mkdir(parents=True, exist_ok=True)
    done_path = done_dir / "REQ-003.json"
    done_path.write_text("{}\n", encoding="utf-8")

    payload = _base_payload("REQ-003", tmp_path / "station")
    ready_path = _write_ready(factory_root, payload)

    result = module.main(["--factory-root", str(factory_root)])
    assert result == 0
    assert ready_path.exists()

    dashboard_path = factory_root / "dashboards" / "seal_inbox_v1.jsonl"
    last_entry = json.loads(dashboard_path.read_text(encoding="utf-8").splitlines()[-1])
    assert last_entry["status"] == "SKIPPED"
