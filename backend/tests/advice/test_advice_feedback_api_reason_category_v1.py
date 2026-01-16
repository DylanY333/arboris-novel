from __future__ import annotations

import httpx
import pytest
from fastapi import FastAPI

from app.api.advice_feedback_api_v1 import router
from app.services.advice.advice_audit_logger_v1 import (
    clear_advice_audit_entries_v1,
    record_advice_audit_v1,
)
from app.services.advice.advice_feedback_service_v1 import clear_feedback_audit_events_v1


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
async def test_feedback_invalid_reason_returns_400(client):
    clear_feedback_audit_events_v1()
    clear_advice_audit_entries_v1()
    resp = await client.post(
        "/api/advice/feedback",
        json={"advice_id": "adv-1", "action": "accept", "reason": "invalid"},
    )
    assert resp.status_code == 400


@pytest.mark.anyio
async def test_feedback_category_mismatch_returns_400(client):
    clear_feedback_audit_events_v1()
    clear_advice_audit_entries_v1()
    record_advice_audit_v1(request_id="adv-1", actor="user-1", category="plot")
    resp = await client.post(
        "/api/advice/feedback",
        json={"advice_id": "adv-1", "action": "accept", "category": "style"},
    )
    assert resp.status_code == 400


@pytest.mark.anyio
async def test_feedback_category_match_returns_200(client):
    clear_feedback_audit_events_v1()
    clear_advice_audit_entries_v1()
    record_advice_audit_v1(request_id="adv-1", actor="user-1", category="plot")
    resp = await client.post(
        "/api/advice/feedback",
        json={
            "advice_id": "adv-1",
            "action": "accept",
            "reason": "clarity",
            "category": "plot",
        },
    )
    assert resp.status_code == 200
    assert resp.json().get("event_id")
