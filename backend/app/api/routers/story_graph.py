from __future__ import annotations

from typing import List, Optional

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from ...core.dependencies import get_current_user
from ...db.session import get_session
from ...schemas.story_graph import (
    CharacterStateSnapshotCreate,
    CharacterStateSnapshotRead,
    StoryGraphEdgeCreate,
    StoryGraphEdgeRead,
    StoryGraphNodeCreate,
    StoryGraphNodeRead,
    StoryGraphNodeUpdate,
)
from ...schemas.user import UserInDB
from ...services.story_graph_service import StoryGraphService

router = APIRouter(prefix="/api/story-graph", tags=["Story Graph"])


def get_service(session: AsyncSession) -> StoryGraphService:
    return StoryGraphService(session)


# ------------------------------------------------------------------
# 節點
# ------------------------------------------------------------------
@router.post("/nodes", response_model=StoryGraphNodeRead, status_code=status.HTTP_201_CREATED)
async def create_story_graph_node(
    payload: StoryGraphNodeCreate,
    session: AsyncSession = Depends(get_session),
    current_user: UserInDB = Depends(get_current_user),
) -> StoryGraphNodeRead:
    service = get_service(session)
    return await service.create_node(current_user.id, payload)


@router.get("/nodes", response_model=List[StoryGraphNodeRead])
async def list_story_graph_nodes(
    project_id: str = Query(..., description="專案 ID"),
    node_type: Optional[str] = Query(None, description="節點類型過濾"),
    search: Optional[str] = Query(None, description="名稱模糊搜尋"),
    session: AsyncSession = Depends(get_session),
    current_user: UserInDB = Depends(get_current_user),
) -> List[StoryGraphNodeRead]:
    service = get_service(session)
    return await service.list_nodes(
        current_user.id,
        project_id=project_id,
        node_type=node_type,
        search=search,
    )


@router.put("/nodes/{node_id}", response_model=StoryGraphNodeRead)
async def update_story_graph_node(
    node_id: int,
    payload: StoryGraphNodeUpdate,
    session: AsyncSession = Depends(get_session),
    current_user: UserInDB = Depends(get_current_user),
) -> StoryGraphNodeRead:
    service = get_service(session)
    return await service.update_node(current_user.id, node_id, payload)


@router.delete("/nodes/{node_id}", status_code=status.HTTP_200_OK)
async def delete_story_graph_node(
    node_id: int,
    session: AsyncSession = Depends(get_session),
    current_user: UserInDB = Depends(get_current_user),
) -> None:
    service = get_service(session)
    await service.delete_node(current_user.id, node_id)


# ------------------------------------------------------------------
# 邊
# ------------------------------------------------------------------
@router.post("/edges", response_model=StoryGraphEdgeRead, status_code=status.HTTP_201_CREATED)
async def create_story_graph_edge(
    payload: StoryGraphEdgeCreate,
    session: AsyncSession = Depends(get_session),
    current_user: UserInDB = Depends(get_current_user),
) -> StoryGraphEdgeRead:
    service = get_service(session)
    return await service.create_edge(current_user.id, payload)


@router.get("/edges", response_model=List[StoryGraphEdgeRead])
async def list_story_graph_edges(
    project_id: str = Query(..., description="專案 ID"),
    node_id: Optional[int] = Query(None, description="節點 ID，過濾與該節點相關的邊"),
    session: AsyncSession = Depends(get_session),
    current_user: UserInDB = Depends(get_current_user),
) -> List[StoryGraphEdgeRead]:
    service = get_service(session)
    return await service.list_edges(
        current_user.id,
        project_id=project_id,
        node_id=node_id,
    )


@router.delete("/edges/{edge_id}", status_code=status.HTTP_200_OK)
async def delete_story_graph_edge(
    edge_id: int,
    session: AsyncSession = Depends(get_session),
    current_user: UserInDB = Depends(get_current_user),
) -> None:
    service = get_service(session)
    await service.delete_edge(current_user.id, edge_id)


# ------------------------------------------------------------------
# 角色狀態快照
# ------------------------------------------------------------------
@router.post("/snapshots", response_model=CharacterStateSnapshotRead, status_code=status.HTTP_201_CREATED)
async def create_character_snapshot(
    payload: CharacterStateSnapshotCreate,
    session: AsyncSession = Depends(get_session),
    current_user: UserInDB = Depends(get_current_user),
) -> CharacterStateSnapshotRead:
    service = get_service(session)
    return await service.create_snapshot(current_user.id, payload)


@router.get("/snapshots", response_model=List[CharacterStateSnapshotRead])
async def list_character_snapshots(
    project_id: str = Query(..., description="專案 ID"),
    node_id: Optional[int] = Query(None, description="角色節點 ID"),
    chapter_id: Optional[int] = Query(None, description="章節 ID"),
    session: AsyncSession = Depends(get_session),
    current_user: UserInDB = Depends(get_current_user),
) -> List[CharacterStateSnapshotRead]:
    service = get_service(session)
    return await service.list_snapshots(
        current_user.id,
        project_id=project_id,
        node_id=node_id,
        chapter_id=chapter_id,
    )


@router.delete("/snapshots/{snapshot_id}", status_code=status.HTTP_200_OK)
async def delete_character_snapshot(
    snapshot_id: int,
    session: AsyncSession = Depends(get_session),
    current_user: UserInDB = Depends(get_current_user),
) -> None:
    service = get_service(session)
    await service.delete_snapshot(current_user.id, snapshot_id)
