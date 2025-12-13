from __future__ import annotations

from typing import List, Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from ...core.dependencies import get_current_user
from ...db.session import get_session
from ...schemas.inspiration import (
    CreativeBranchRequest,
    CreativeEdgeLinkRequest,
    CreativeEdgeRead,
    CreativeNodeRead,
    IdeaEvaluationRecordRead,
)
from ...schemas.user import UserInDB
from ...services.creative_service import CreativeService

router = APIRouter(prefix="/api/creative", tags=["Creative Graph"])


def get_service(session: AsyncSession = Depends(get_session)) -> CreativeService:
    return CreativeService(session)


@router.get("/nodes", response_model=List[CreativeNodeRead])
async def list_creative_nodes(
    project_id: str = Query(..., description="小說專案 ID"),
    types: Optional[str] = Query(default=None, description="以逗號分隔的節點類型"),
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    service: CreativeService = Depends(get_service),
    current_user: UserInDB = Depends(get_current_user),
) -> List[CreativeNodeRead]:
    node_types = [t.strip() for t in types.split(",") if t.strip()] if types else None
    return await service.list_nodes(
        current_user.id,
        project_id,
        node_types=node_types,
        limit=limit,
        offset=offset,
    )


@router.post("/branch", response_model=CreativeNodeRead)
async def branch_node(
    payload: CreativeBranchRequest,
    service: CreativeService = Depends(get_service),
    current_user: UserInDB = Depends(get_current_user),
) -> CreativeNodeRead:
    return await service.branch_node(current_user.id, payload)


@router.get("/edges", response_model=List[CreativeEdgeRead])
async def list_edges(
    project_id: str = Query(..., description="小說專案 ID"),
    rel: Optional[str] = Query(default=None, description="關係類型"),
    service: CreativeService = Depends(get_service),
    current_user: UserInDB = Depends(get_current_user),
) -> List[CreativeEdgeRead]:
    return await service.list_edges(current_user.id, project_id, rel=rel)


@router.post("/edges", response_model=CreativeEdgeRead)
async def link_nodes(
    payload: CreativeEdgeLinkRequest,
    service: CreativeService = Depends(get_service),
    current_user: UserInDB = Depends(get_current_user),
) -> CreativeEdgeRead:
    return await service.link_nodes(current_user.id, payload)


@router.get("/evaluations", response_model=List[IdeaEvaluationRecordRead])
async def list_evaluations(
    project_id: str = Query(..., description="小說專案 ID"),
    limit: int = Query(default=30, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    service: CreativeService = Depends(get_service),
    current_user: UserInDB = Depends(get_current_user),
) -> List[IdeaEvaluationRecordRead]:
    return await service.list_evaluations(current_user.id, project_id, limit=limit, offset=offset)
