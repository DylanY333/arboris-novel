from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from ...core.dependencies import get_current_user
from ...db.session import get_session
from ...schemas.council import (
    CouncilAskRequest,
    CouncilAskResponse,
    CouncilLogListResponse,
    CouncilLogRead,
    CouncilRunRequest,
)
from ...schemas.user import UserInDB
from ...services.model_council_service import ModelCouncilService

router = APIRouter(prefix="/api/council", tags=["Model Council"])


def get_service(session: AsyncSession = Depends(get_session)) -> ModelCouncilService:
    return ModelCouncilService(session)


@router.post("/ask", response_model=CouncilAskResponse)
async def preview_council(
    payload: CouncilAskRequest,
    service: ModelCouncilService = Depends(get_service),
    current_user: UserInDB = Depends(get_current_user),
) -> CouncilAskResponse:
    return await service.preview_session(current_user.id, payload)


@router.post("/run", response_model=CouncilLogRead)
async def run_council(
    payload: CouncilRunRequest,
    service: ModelCouncilService = Depends(get_service),
    current_user: UserInDB = Depends(get_current_user),
) -> CouncilLogRead:
    return await service.run_session(current_user.id, payload)


@router.get("/logs", response_model=CouncilLogListResponse)
async def list_logs(
    project_id: str = Query(..., description="專案 ID"),
    chapter_id: int | None = Query(None, description="章節 ID，可選"),
    limit: int = Query(10, ge=1, le=100),
    offset: int = Query(0, ge=0),
    service: ModelCouncilService = Depends(get_service),
    current_user: UserInDB = Depends(get_current_user),
) -> CouncilLogListResponse:
    return await service.list_logs(
        current_user.id,
        project_id=project_id,
        chapter_id=chapter_id,
        limit=limit,
        offset=offset,
    )
