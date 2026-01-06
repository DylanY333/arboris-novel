from __future__ import annotations

from fastapi import APIRouter

from app.services.advice.advice_feedback_metrics_v1 import snapshot_feedback_metrics_v1


router = APIRouter(prefix="/api/advice", tags=["Advice Metrics"])


@router.get("/metrics")
async def get_advice_metrics() -> dict:
    return {"metrics": snapshot_feedback_metrics_v1()}


__all__ = ["router"]
