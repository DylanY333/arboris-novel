from __future__ import annotations

from typing import Optional

from fastapi import APIRouter
from pydantic import BaseModel

from app.services.advice.advice_feedback_service_v1 import (
    AdviceFeedbackInput,
    submit_advice_feedback_v1,
)


router = APIRouter(prefix="/api/advice", tags=["Advice Feedback"])


class AdviceFeedbackRequest(BaseModel):
    advice_id: Optional[str] = None
    action: Optional[str] = None
    reason: Optional[str] = None
    author_id: Optional[str] = None
    category: Optional[str] = None


@router.post("/feedback")
async def post_advice_feedback(payload: AdviceFeedbackRequest) -> dict:
    event_id = submit_advice_feedback_v1(
        AdviceFeedbackInput(
            advice_id=payload.advice_id or "",
            action=payload.action or "",
            reason=payload.reason,
            author_id=payload.author_id,
            category=payload.category,
        )
    )
    return {"event_id": event_id}


__all__ = ["router", "AdviceFeedbackRequest"]
