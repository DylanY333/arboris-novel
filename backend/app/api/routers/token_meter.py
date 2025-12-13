from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession

from ...core.dependencies import get_current_user
from ...db.session import get_session
from ...schemas.token_meter import (
    TokenEstimateRequest,
    TokenEstimateResponse,
    TokenUsageCreate,
    TokenUsageListResponse,
    TokenUsageRead,
    TokenUsageSummary,
)
from ...schemas.user import UserInDB
from ...services.novel_service import NovelService
from ...services.token_meter_service import TokenMeterService
from fastapi import Response

router = APIRouter(prefix="/api/tokens", tags=["Token Meter"])


def get_service(session: AsyncSession) -> TokenMeterService:
    return TokenMeterService(session)


async def _ensure_project_scope(novel_service: NovelService, current_user: UserInDB, project_id: Optional[str]) -> None:
    if project_id:
        await novel_service.ensure_project_owner(project_id, current_user.id)
    elif not current_user.is_admin:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="需要指定 project_id")


@router.post("/estimate", response_model=TokenEstimateResponse)
async def estimate_tokens(
    payload: TokenEstimateRequest,
    session: AsyncSession = Depends(get_session),
    current_user: UserInDB = Depends(get_current_user),
) -> TokenEstimateResponse:
    novel_service = NovelService(session)
    if payload.project_id:
        await novel_service.ensure_project_owner(payload.project_id, current_user.id)
    service = get_service(session)
    return await service.estimate_cost(payload)


@router.post("/usage", response_model=TokenUsageRead, status_code=status.HTTP_201_CREATED)
async def record_token_usage(
    payload: TokenUsageCreate,
    session: AsyncSession = Depends(get_session),
    current_user: UserInDB = Depends(get_current_user),
) -> TokenUsageRead:
    novel_service = NovelService(session)
    await novel_service.ensure_project_owner(payload.project_id, current_user.id)
    service = get_service(session)
    record = await service.record_usage(
        project_id=payload.project_id,
        chapter_id=payload.chapter_id,
        provider=payload.provider,
        model=payload.model,
        prompt_tokens=payload.prompt_tokens,
        completion_tokens=payload.completion_tokens,
        context_tokens=payload.context_tokens,
        cost_override=payload.cost_override,
        metadata=payload.metadata,
    )
    return TokenUsageRead.model_validate(record)


@router.get("/usage", response_model=TokenUsageListResponse)
async def list_token_usage(
    project_id: Optional[str] = Query(None),
    chapter_id: Optional[int] = Query(None),
    provider: Optional[str] = Query(None),
    model: Optional[str] = Query(None),
    stage: Optional[str] = Query(None, description="任務階段"),
    flow: Optional[str] = Query(None, description="任務流程"),
    since: Optional[datetime] = Query(None, description="起始時間 (ISO)"),
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    session: AsyncSession = Depends(get_session),
    current_user: UserInDB = Depends(get_current_user),
) -> TokenUsageListResponse:
    novel_service = NovelService(session)
    await _ensure_project_scope(novel_service, current_user, project_id)
    service = get_service(session)
    records = await service.list_usage(
        project_id=project_id,
        chapter_id=chapter_id,
        provider=provider,
        model=model,
        stage=stage,
        flow=flow,
        since=since,
        limit=limit,
        offset=offset,
    )
    return TokenUsageListResponse(
        items=[TokenUsageRead.model_validate(record) for record in records],
        total=len(records),
    )


@router.get("/summary", response_model=TokenUsageSummary)
async def summarize_usage(
    project_id: Optional[str] = Query(None),
    session: AsyncSession = Depends(get_session),
    current_user: UserInDB = Depends(get_current_user),
) -> TokenUsageSummary:
    novel_service = NovelService(session)
    await _ensure_project_scope(novel_service, current_user, project_id)
    service = get_service(session)
    result = await service.summarize_usage(project_id)
    return TokenUsageSummary(**result)


@router.get("/export")
async def export_usage(
    project_id: str = Query(..., description="專案 ID"),
    since: Optional[datetime] = Query(None, description="起始時間 (ISO，可空)"),
    stage: Optional[str] = Query(None, description="任務階段"),
    flow: Optional[str] = Query(None, description="任務流程"),
    format: str = Query("csv", regex="^(csv|json)$"),
    limit: int = Query(1000, ge=1, le=5000),
    session: AsyncSession = Depends(get_session),
    current_user: UserInDB = Depends(get_current_user),
):
    novel_service = NovelService(session)
    await novel_service.ensure_project_owner(project_id, current_user.id)
    service = get_service(session)
    records = await service.list_usage(
        project_id=project_id,
        chapter_id=None,
        provider=None,
        model=None,
        stage=stage,
        flow=flow,
        since=since,
        limit=limit,
        offset=0,
    )
    meta_records = []
    for rec in records:
        meta = getattr(rec, "metadata_", None) or {}
        stage = meta.get("stage") if isinstance(meta, dict) else ""
        flow = meta.get("flow") if isinstance(meta, dict) else ""
        meta_records.append(
            {
                "id": rec.id,
                "occurred_at": rec.occurred_at.isoformat() if rec.occurred_at else "",
                "project_id": rec.project_id,
                "chapter_id": rec.chapter_id,
                "provider": rec.provider,
                "model": rec.model,
                "cost": float(rec.cost or 0),
                "currency": rec.currency or "USD",
                "total_tokens": rec.total_tokens or 0,
                "stage": stage or "",
                "flow": flow or "",
            }
        )
    if format == "json":
        return meta_records
    headers = ["id", "occurred_at", "project_id", "chapter_id", "provider", "model", "cost", "currency", "total_tokens", "stage", "flow"]
    lines = [",".join(headers)]
    for item in meta_records:
        lines.append(
            ",".join(
                [
                    str(item["id"]),
                    item["occurred_at"],
                    item["project_id"] or "",
                    str(item["chapter_id"] or ""),
                    item["provider"] or "",
                    item["model"] or "",
                    str(item["cost"]),
                    item["currency"],
                    str(item["total_tokens"]),
                    item["stage"],
                    item["flow"],
                ]
            )
        )
    csv_data = "\n".join(lines)
    return Response(content=csv_data, media_type="text/csv")
