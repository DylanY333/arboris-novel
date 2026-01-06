from __future__ import annotations

import json
from pathlib import Path

import httpx
import pytest
from fastapi import FastAPI

from app.api.writingdesk_snapshot_api_v1 import router


def _write_index(root: Path, payload: dict) -> None:
    index_path = root / "data" / "snapshots" / "snapshot_index.json"
    index_path.parent.mkdir(parents=True, exist_ok=True)
    index_path.write_text(json.dumps(payload), encoding="utf-8")


def _write_snapshot(root: Path, snapshot_id: str, payload: dict) -> None:
    snapshot_path = root / "data" / "snapshots" / f"{snapshot_id}.json"
    snapshot_path.parent.mkdir(parents=True, exist_ok=True)
    snapshot_path.write_text(json.dumps(payload), encoding="utf-8")


def _make_app() -> FastAPI:
    app = FastAPI()
    app.include_router(router)
    return app


@pytest.fixture
async def client():
    app = _make_app()
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as ac:
        yield ac


@pytest.mark.anyio
async def test_index_exists_returns_json(client, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    index = {"version": "v1", "snapshots": []}
    _write_index(tmp_path, index)

    response = await client.get("/api/writingdesk/snapshots/index")

    assert response.status_code == 200
    assert response.json() == index


@pytest.mark.anyio
async def test_index_missing_returns_404(client, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    response = await client.get("/api/writingdesk/snapshots/index")

    assert response.status_code == 404


@pytest.mark.anyio
async def test_snapshot_id_found_returns_snapshot(client, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    snapshot_id = "snap-1"
    snapshot_body = {
        "task_id": "NS-PE-911-E2E-FullLoop-v1",
        "payload_v3": {},
        "rendered": {"final_prompt": "Observation only."},
        "meta": {},
    }
    _write_snapshot(tmp_path, snapshot_id, snapshot_body)

    index = {
        "version": "v1",
        "snapshots": [
            {
                "snapshot_id": snapshot_id,
                "snapshot_sha256": "sha",
                "created_at": "2025-01-01T00:00:00Z",
                "relative_path": f"data/snapshots/{snapshot_id}.json",
                "producer_task_id": "NS-PE-911-E2E-FullLoop-v1",
            }
        ],
    }
    _write_index(tmp_path, index)

    response = await client.get(f"/api/writingdesk/snapshots/{snapshot_id}")

    assert response.status_code == 200
    assert response.json() == snapshot_body


@pytest.mark.anyio
async def test_snapshot_id_missing_returns_404(client, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    index = {
        "version": "v1",
        "snapshots": [
            {
                "snapshot_id": "snap-1",
                "snapshot_sha256": "sha",
                "created_at": "2025-01-01T00:00:00Z",
                "relative_path": "data/snapshots/snap-1.json",
                "producer_task_id": "NS-PE-911-E2E-FullLoop-v1",
            }
        ],
    }
    _write_index(tmp_path, index)

    response = await client.get("/api/writingdesk/snapshots/missing")

    assert response.status_code == 404


@pytest.mark.anyio
async def test_snapshot_file_missing_returns_404(client, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    index = {
        "version": "v1",
        "snapshots": [
            {
                "snapshot_id": "snap-1",
                "snapshot_sha256": "sha",
                "created_at": "2025-01-01T00:00:00Z",
                "relative_path": "data/snapshots/snap-1.json",
                "producer_task_id": "NS-PE-911-E2E-FullLoop-v1",
            }
        ],
    }
    _write_index(tmp_path, index)

    response = await client.get("/api/writingdesk/snapshots/snap-1")

    assert response.status_code == 404
