import hashlib
import json
from pathlib import Path

from app.services.prompt_engine import e2e_render_snapshot_v1
from app.services.prompt_engine.snapshot_index_writer_v1 import record_snapshot


def read_index(path: Path) -> dict:
    return __import__("json").loads(path.read_text(encoding="utf-8"))


def file_sha256(path: Path) -> str:
    sha = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(8192), b""):
            sha.update(chunk)
    return sha.hexdigest()


def read_snapshot(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def test_index_create_and_append(tmp_path: Path) -> None:
    index_path = tmp_path / "data/snapshots/snapshot_index.json"

    created = record_snapshot(
        snapshot_body={"a": 1},
        producer_task_id="NS-PE-911-E2E-FullLoop-v1",
        created_at="2025-01-01T00:00:00Z",
        root_dir=tmp_path,
    )
    assert created["created"] is True
    assert created["created_at"] == "2025-01-01T00:00:00Z"
    data = read_index(index_path)
    assert data["version"] == "v1"
    assert len(data["snapshots"]) == 1
    entry = data["snapshots"][0]
    snapshot_path = tmp_path / entry["relative_path"]
    assert created["snapshot_id"] == entry["snapshot_id"]
    assert created["snapshot_sha256"] == entry["snapshot_sha256"]
    assert created["relative_path"] == entry["relative_path"]
    persisted = read_snapshot(snapshot_path)
    assert persisted["snapshot_id"] == entry["snapshot_id"]
    assert persisted["snapshot_sha256"] == entry["snapshot_sha256"]
    assert persisted["sha256"] == entry["snapshot_sha256"]

    created_second = record_snapshot(
        snapshot_body={"b": 2},
        producer_task_id="NS-PE-911-E2E-FullLoop-v1",
        created_at="2025-01-02T00:00:00Z",
        root_dir=tmp_path,
    )
    assert created_second["created"] is True
    data = read_index(index_path)
    assert len(data["snapshots"]) == 2
    assert data["snapshots"][0]["created_at"] == "2025-01-02T00:00:00Z"
    entry = data["snapshots"][0]
    snapshot_path = tmp_path / entry["relative_path"]
    assert created_second["snapshot_id"] == entry["snapshot_id"]
    assert created_second["snapshot_sha256"] == entry["snapshot_sha256"]
    persisted = read_snapshot(snapshot_path)
    assert persisted["snapshot_id"] == entry["snapshot_id"]
    assert persisted["snapshot_sha256"] == entry["snapshot_sha256"]


def test_idempotent_snapshot_id(tmp_path: Path) -> None:
    index_path = tmp_path / "data/snapshots/snapshot_index.json"
    first = record_snapshot(
        snapshot_body={"x": 1},
        producer_task_id="NS-PE-911-E2E-FullLoop-v1",
        created_at="2025-01-01T00:00:00Z",
        root_dir=tmp_path,
    )
    second = record_snapshot(
        snapshot_body={"x": 1},
        producer_task_id="NS-PE-911-E2E-FullLoop-v1",
        created_at="2025-01-01T00:00:00Z",
        root_dir=tmp_path,
    )
    data = read_index(index_path)
    assert len(data["snapshots"]) == 1
    entry = data["snapshots"][0]
    snapshot_path = tmp_path / entry["relative_path"]
    assert first["created"] is True
    assert second["created"] is False
    assert first["snapshot_id"] == second["snapshot_id"] == entry["snapshot_id"]
    assert first["snapshot_sha256"] == second["snapshot_sha256"] == entry["snapshot_sha256"]
    persisted = read_snapshot(snapshot_path)
    assert persisted["snapshot_id"] == entry["snapshot_id"]
    assert persisted["snapshot_sha256"] == entry["snapshot_sha256"]


def test_renderer_calls_writer(monkeypatch) -> None:
    calls = {}

    def fake_record_snapshot(*, snapshot_body, producer_task_id, created_at=None, root_dir=None):
        calls["producer_task_id"] = producer_task_id
        calls["snapshot_body"] = snapshot_body
        return True

    monkeypatch.setattr(e2e_render_snapshot_v1, "record_snapshot", fake_record_snapshot)

    out = e2e_render_snapshot_v1.build_e2e_render_snapshot(payload_v3={})
    assert calls["producer_task_id"] == "NS-PE-911-E2E-FullLoop-v1"
    assert calls["snapshot_body"]["final_prompt"] == out["final_prompt"]
