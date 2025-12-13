from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from ...core.dependencies import get_current_user
from ...db.session import get_session
from ...schemas.user import UserInDB
from ...services.orchestrator_service import OrchestratorJob, OrchestratorService

router = APIRouter(prefix="/api/orchestrator", tags=["Orchestrator"])


def get_service(session: AsyncSession = Depends(get_session)) -> OrchestratorService:
    return OrchestratorService(session)


@router.post("/run")
async def run_orchestrator(
    payload: dict,
    service: OrchestratorService = Depends(get_service),
    current_user: UserInDB = Depends(get_current_user),
):
    """
    頂層協調器的占位端點。
    後續會串接 ResourceBinder / Context / Writer / Council / TokenMeter。
    """
    job = OrchestratorJob(
        project_id=payload.get("project_id"),
        chapter_id=payload.get("chapter_id"),
        user_id=current_user.id,
        prompt=payload.get("prompt") or "",
        mode=payload.get("mode") or "write",
        extra=payload,
    )
    result = await service.run_chapter(job)
    if not result.success:
        status_code = result.metadata.get("status_code") if isinstance(result.metadata, dict) else None
        raise HTTPException(
            status_code=status_code or status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=result.error or "Orchestrator 執行失敗",
        )
    return {
        "content": result.content,
        "metadata": result.metadata,
    }
