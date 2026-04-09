from __future__ import annotations

from types import SimpleNamespace

import httpx
import pytest
from fastapi import FastAPI

from app.api.routers import openclaw_assistant as router_mod
from app.core.dependencies import get_current_user
from app.services.hook_chain_ledger_service_v2 import HookChainLedgerServiceV2


@pytest.fixture
async def client(tmp_path, monkeypatch):
    class _Ledger(HookChainLedgerServiceV2):
        def __init__(self):
            super().__init__(ledger_path=tmp_path / "hook_chain_ledger_v2.json")

    monkeypatch.setattr(router_mod, "HookChainLedgerServiceV2", _Ledger)

    app = FastAPI()
    app.include_router(router_mod.router)
    app.dependency_overrides[get_current_user] = lambda: SimpleNamespace(id="u-1")

    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as ac:
        yield ac


@pytest.mark.anyio
async def test_assistant_endpoint_returns_governed_fields(client):
    resp = await client.post(
        "/api/openclaw/assistant",
        json={
            "project_id": "proj-1",
            "chapter_id": "ch-1",
            "intent": "prompt_review",
            "payload_v3_ref": {"scene_type": "scene"},
            "constraints": {},
            "safety_mode": "execute_guarded",
        },
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["intent_label_zh"] == "提示詞審查"
    assert body["assistant_plan"]
    assert body["memory_reads"]
    assert body["mutation_plan_ref"]["requires_reviewer_verdict"] is True
    assert body["rollbackability"]["rollback_required"] is True
    assert body["evidence_ref"]["evidence_id"]


@pytest.mark.anyio
async def test_hook_create_and_resolve_flow(client):
    create = await client.post(
        "/api/openclaw/hooks?chapter_id=ch-2",
        json={
            "introduced_chapter": "ch-2",
            "intensity_score": 0.8,
            "expected_resolve_chapter": "ch-4",
            "payoff_type": "reveal",
            "reader_retention_target": 0.7,
            "linked_scene_ids": ["scene-2"],
        },
    )
    assert create.status_code == 200
    hook_id = create.json()["hook_id"]

    resolve = await client.post(
        f"/api/openclaw/hooks/{hook_id}/resolve",
        json={"resolve_chapter": "ch-4", "payoff_type": "twist"},
    )
    assert resolve.status_code == 200
    assert resolve.json()["status"] == "resolved"


@pytest.mark.anyio
async def test_feedback_endpoint_accepts_event(client):
    resp = await client.post(
        "/api/openclaw/feedback",
        json={
            "chapter_id": "ch-9",
            "reader_retention_score": 0.6,
            "emotion_density_score": 0.65,
            "hook_closure_rate": 0.2,
            "revision_outcome": "adopted",
            "source": "assistant",
        },
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["accepted"] is True
    assert body["event_count"] >= 1
