from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from ...core.dependencies import get_current_user
from ...db.session import get_session
from ...schemas.resource_plan import ResourcePlanGenerateRequest, ResourcePlanRead
from ...schemas.user import UserInDB
from ...services.resource_binder_service import ResourceBinderService

router = APIRouter(prefix="/api/resource-binder", tags=["Resource Binder"])


def get_service(session: AsyncSession) -> ResourceBinderService:
    return ResourceBinderService(session)


@router.post("/plan", response_model=ResourcePlanRead)
async def generate_resource_plan(
    payload: ResourcePlanGenerateRequest,
    session: AsyncSession = Depends(get_session),
    current_user: UserInDB = Depends(get_current_user),
) -> ResourcePlanRead:
    service = get_service(session)
    return await service.generate_plan(current_user.id, payload)


@router.get("/plan", response_model=ResourcePlanRead)
async def fetch_resource_plan(
    project_id: str = Query(...),
    chapter_id: Optional[int] = Query(None),
    session: AsyncSession = Depends(get_session),
    current_user: UserInDB = Depends(get_current_user),
) -> ResourcePlanRead:
    service = get_service(session)
    return await service.get_plan(current_user.id, project_id, chapter_id)
