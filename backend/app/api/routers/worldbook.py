from __future__ import annotations

from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from ...core.dependencies import get_current_user
from ...db.session import get_session
from ...schemas.user import UserInDB
from ...schemas.worldbook import WorldbookEntityCreate, WorldbookEntityRead, WorldbookEntityUpdate
from ...services.worldbook_service import WorldbookService

router = APIRouter(prefix="/api/worldbook", tags=["Worldbook"])


def get_service(session: AsyncSession = Depends(get_session)) -> WorldbookService:
    return WorldbookService(session)


@router.get("/entities", response_model=list[WorldbookEntityRead])
async def list_entities(
    project_id: str | None = Query(None),
    service: WorldbookService = Depends(get_service),
    current_user: UserInDB = Depends(get_current_user),
) -> list[WorldbookEntityRead]:
    entities = await service.list(project_id=project_id)
    return [WorldbookEntityRead.model_validate(e) for e in entities]


@router.post("/entities", response_model=WorldbookEntityRead)
async def create_entity(
    payload: WorldbookEntityCreate,
    service: WorldbookService = Depends(get_service),
    current_user: UserInDB = Depends(get_current_user),
) -> WorldbookEntityRead:
    created = await service.create(payload)
    return WorldbookEntityRead.model_validate(created)


@router.patch("/entities/{entity_id}", response_model=WorldbookEntityRead)
async def update_entity(
    entity_id: int,
    payload: WorldbookEntityUpdate,
    service: WorldbookService = Depends(get_service),
    current_user: UserInDB = Depends(get_current_user),
) -> WorldbookEntityRead:
    updated = await service.update(entity_id, payload)
    if not updated:
        raise HTTPException(status_code=404, detail="Entity not found")
    return WorldbookEntityRead.model_validate(updated)


@router.delete("/entities/{entity_id}")
async def delete_entity(
    entity_id: int,
    service: WorldbookService = Depends(get_service),
    current_user: UserInDB = Depends(get_current_user),
) -> dict:
    ok = await service.delete(entity_id)
    if not ok:
        raise HTTPException(status_code=404, detail="Entity not found")
    return {"ok": True}


@router.get("/entities/{entity_id}/context")
async def get_entity_context(
    entity_id: int,
    service: WorldbookService = Depends(get_service),
    current_user: UserInDB = Depends(get_current_user),
) -> dict:
    entity = await service.get(entity_id)
    if not entity:
        raise HTTPException(status_code=404, detail="Entity not found")
    return {
        "entity": WorldbookEntityRead.model_validate(entity),
        "recent_notes": [],  # TODO: integrate NovelMemory
        "related_rag_snippets": [],  # TODO: integrate RAG snippets
    }
