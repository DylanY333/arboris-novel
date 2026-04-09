from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from ...core.dependencies import get_current_user
from ...db.session import get_session
from ...schemas.user import UserInDB
from ...schemas.worldbook import (
    WorldbookCharacterWithProfile,
    WorldbookContextResponse,
    WorldbookEntityContextResponse,
    WorldbookEntityCreate,
    WorldbookEntityRead,
    WorldbookEntityUpdate,
)
from ...services.worldbook_service import WorldbookService

router = APIRouter(prefix="/api/worldbook", tags=["Worldbook"])


def get_service(session: AsyncSession = Depends(get_session)) -> WorldbookService:
    return WorldbookService(session)


@router.get("/entities", response_model=list[WorldbookEntityRead])
async def list_entities(
    project_id: str | None = Query(None, description="可選專案 ID 過濾"),
    service: WorldbookService = Depends(get_service),
    current_user: UserInDB = Depends(get_current_user),
) -> list[WorldbookEntityRead]:
    entities = await service.list(project_id=project_id)
    return [WorldbookEntityRead.model_validate(item) for item in entities]


@router.post("/entities", response_model=WorldbookEntityRead)
async def create_entity(
    payload: WorldbookEntityCreate,
    service: WorldbookService = Depends(get_service),
    current_user: UserInDB = Depends(get_current_user),
) -> WorldbookEntityRead:
    created = await service.create(payload)
    return WorldbookEntityRead.model_validate(created)


@router.get("/entities/{entity_id}", response_model=WorldbookEntityRead)
async def get_entity(
    entity_id: int,
    service: WorldbookService = Depends(get_service),
    current_user: UserInDB = Depends(get_current_user),
) -> WorldbookEntityRead:
    entity = await service.get(entity_id)
    if not entity:
        raise HTTPException(status_code=404, detail="Worldbook entity not found")
    return WorldbookEntityRead.model_validate(entity)


@router.patch("/entities/{entity_id}", response_model=WorldbookEntityRead)
async def update_entity(
    entity_id: int,
    payload: WorldbookEntityUpdate,
    service: WorldbookService = Depends(get_service),
    current_user: UserInDB = Depends(get_current_user),
) -> WorldbookEntityRead:
    updated = await service.update(entity_id, payload)
    if not updated:
        raise HTTPException(status_code=404, detail="Worldbook entity not found")
    return WorldbookEntityRead.model_validate(updated)


@router.get("/entities/{entity_id}/context", response_model=WorldbookEntityContextResponse)
async def get_entity_context(
    entity_id: int,
    service: WorldbookService = Depends(get_service),
    current_user: UserInDB = Depends(get_current_user),
) -> WorldbookEntityContextResponse:
    entity = await service.get(entity_id)
    if not entity:
        raise HTTPException(status_code=404, detail="Worldbook entity not found")

    details = await service.get_entity_context_details(entity)
    return WorldbookEntityContextResponse(
        entity=WorldbookEntityRead.model_validate(entity),
        recent_notes=details.get("recent_notes") or [],
        related_rag_snippets=[{"text": item} for item in (details.get("related_rag_snippets") or [])],
        retrieval_provenance=details.get("retrieval_provenance")
        or {
            "strategy": "unavailable",
            "worldbook_filters_applied": False,
            "worldbook_hints_applied": False,
            "fallback_used": False,
            "snippet_count": 0,
        },
    )


@router.get("/characters/{entity_id}", response_model=WorldbookCharacterWithProfile)
async def get_worldbook_character(
    entity_id: int,
    include_profile: bool = Query(
        False, description="Set true to embed CharacterProfile via profileRef; keeps CharacterProfile as source of truth."
    ),
    service: WorldbookService = Depends(get_service),
    current_user: UserInDB = Depends(get_current_user),
) -> WorldbookCharacterWithProfile:
    detail = await service.get_character_with_profile(entity_id, include_profile=include_profile)
    if not detail:
        raise HTTPException(status_code=404, detail="Worldbook character not found")
    return detail


@router.get("/context", response_model=WorldbookContextResponse)
async def get_worldbook_context(
    project_id: str,
    novel_id: str | None = None,
    chapter_id: str | None = None,
    service: WorldbookService = Depends(get_service),
    current_user: UserInDB = Depends(get_current_user),
) -> WorldbookContextResponse:
    data = await service.get_context(project_id=project_id, novel_id=novel_id, chapter_id=chapter_id)
    return WorldbookContextResponse.model_validate(data)
