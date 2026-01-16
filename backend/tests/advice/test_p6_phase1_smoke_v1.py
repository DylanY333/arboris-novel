from __future__ import annotations

import httpx
import pytest
from fastapi import FastAPI

from app.api.advice_metrics_api_v1 import router as metrics_router
from app.services.advice.advice_audit_logger_v1 import (
    clear_advice_audit_entries_v1,
    record_advice_audit_v1,
)
from app.services.advice.advice_entry_api_v1 import AdviceEntryRequest, create_advice_entry_v1
from app.services.advice.advice_feedback_metrics_v1 import (
    reset_feedback_metrics_v1,
    snapshot_feedback_metrics_v1,
)
from app.services.advice.advice_feedback_service_v1 import (
    AdviceFeedbackInput,
    clear_feedback_audit_events_v1,
    submit_advice_feedback_v1,
)
from app.services.advice.advice_output_envelope_v1 import build_advice_output_envelope_v1


def _make_app() -> FastAPI:
    app = FastAPI()
    app.include_router(metrics_router)
    return app


@pytest.mark.anyio
async def test_p6_phase1_smoke_feedback_metrics_flow():
    clear_advice_audit_entries_v1()
    clear_feedback_audit_events_v1()
    reset_feedback_metrics_v1()

    request = AdviceEntryRequest(author_confirmed=True, actor="user-1")
    entry = create_advice_entry_v1(request)
    build_advice_output_envelope_v1(content="建議內容", author_confirmed=True)
    record_advice_audit_v1(request_id=entry.request_id, actor=request.actor or "unknown", category="plot")

    event_id = submit_advice_feedback_v1(
        AdviceFeedbackInput(
            advice_id=entry.request_id,
            action="accept",
            reason="clarity",
            author_id="user-1",
            category="plot",
        )
    )
    assert event_id

    snapshot = snapshot_feedback_metrics_v1()
    assert snapshot["plot"]["accept"] == 1

    app = _make_app()
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as client:
        resp = await client.get("/api/advice/metrics")
    assert resp.status_code == 200
    payload = resp.json()
    assert payload["metrics"]["plot"]["accept"] == 1
