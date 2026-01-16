from __future__ import annotations

import httpx
import pytest
from fastapi import FastAPI

from app.api.advice_feedback_api_v1 import router
from app.services.advice.advice_feedback_service_v1 import (
    clear_feedback_audit_events_v1,
    list_feedback_audit_events_v1,
)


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
async def test_feedback_missing_advice_id_returns_400(client):
    clear_feedback_audit_events_v1()
    resp = await client.post("/api/advice/feedback", json={"action": "accept"})
    assert resp.status_code == 400


@pytest.mark.anyio
async def test_feedback_invalid_action_returns_400(client):
    clear_feedback_audit_events_v1()
    resp = await client.post(
        "/api/advice/feedback",
        json={"advice_id": "adv-1", "action": "unsupported"},
    )
    assert resp.status_code == 400


@pytest.mark.anyio
async def test_feedback_valid_returns_event_id_and_audit(client):
    clear_feedback_audit_events_v1()
    resp = await client.post(
        "/api/advice/feedback",
        json={"advice_id": "adv-1", "action": "accept"},
    )
    assert resp.status_code == 200
    payload = resp.json()
    assert payload.get("event_id")
    assert list_feedback_audit_events_v1()
