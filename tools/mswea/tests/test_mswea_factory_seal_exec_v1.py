import importlib.util
import json
import sys
from pathlib import Path


def _load_module():
    path = Path("scripts/tools/mswea_factory_seal_exec_v1.py")
    spec = importlib.util.spec_from_file_location("mswea_factory_seal_exec_v1", path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def _write_queue(factory_root: Path, payload: dict) -> Path:
    queue_dir = factory_root / "decision_inbox" / "seal_queue"
    queue_dir.mkdir(parents=True, exist_ok=True)
    path = queue_dir / f"{payload['request_id']}.json"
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
        "guards": ["./scripts/guards/mswea_gov_preflight_entry_v1_run_all.sh"],
    }


def test_seal_exec_dry_run_writes_audit_and_done(tmp_path: Path) -> None:
    module = _load_module()
    factory_root = tmp_path / "factory"
    factory_root.mkdir()

    git_station_root = tmp_path / "station"
    (git_station_root / ".git").mkdir(parents=True)

    payload = _base_payload("REQ-010", git_station_root)
    queue_path = _write_queue(factory_root, payload)

    result = module.main(["--factory-root", str(factory_root)])
    assert result == 0
    assert not queue_path.exists()

    done_path = factory_root / "decision_inbox" / "seal_done" / "REQ-010.json"
    assert done_path.exists()
    done_payload = json.loads(done_path.read_text(encoding="utf-8"))
    assert done_payload["seal_mode"] == "DRY_RUN"

    audit_path = factory_root / "artifacts" / "audit" / "seal_exec_v1.jsonl"
    assert audit_path.exists()
    audit_text = audit_path.read_text(encoding="utf-8")
    assert f"git -C {git_station_root}" in audit_text


def test_seal_exec_rejects_invalid_request(tmp_path: Path) -> None:
    module = _load_module()
    factory_root = tmp_path / "factory"
    factory_root.mkdir()

    git_station_root = tmp_path / "station"
    (git_station_root / ".git").mkdir(parents=True)

    payload = _base_payload("REQ-011", git_station_root)
    payload.pop("merge_chain")
    queue_path = _write_queue(factory_root, payload)

    result = module.main(["--factory-root", str(factory_root)])
    assert result == 0
    assert not queue_path.exists()

    rejected_path = factory_root / "decision_inbox" / "seal_rejected" / "REQ-011.json"
    assert rejected_path.exists()
