from __future__ import annotations

import httpx
import pytest
from fastapi import FastAPI

from app.api.advice_metrics_api_v1 import router
from app.services.advice.advice_feedback_metrics_v1 import (
    record_feedback_metric_v1,
    reset_feedback_metrics_v1,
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
async def test_metrics_api_returns_snapshot(client):
    reset_feedback_metrics_v1()
    record_feedback_metric_v1(category="plot", action="accept")
    resp = await client.get("/api/advice/metrics")
    assert resp.status_code == 200
    payload = resp.json()
    assert payload["metrics"]["plot"]["accept"] == 1
