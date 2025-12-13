from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from ...core.dependencies import get_current_user
from ...db.session import get_session
from ...schemas.story_engine import ContextInspectorRequest, ContextInspectorResponse
from ...schemas.user import UserInDB
from ...services.story_engine.context_inspector_service import ContextInspectorService

router = APIRouter(prefix="/api/story/debug", tags=["StoryEngineDebug"])


def get_service(session: AsyncSession = Depends(get_session)) -> ContextInspectorService:
    return ContextInspectorService(session)


@router.post("/context_inspector", response_model=ContextInspectorResponse, response_model_exclude_none=True)
async def inspect_story_context(
    payload: ContextInspectorRequest,
    service: ContextInspectorService = Depends(get_service),
    current_user: UserInDB = Depends(get_current_user),
) -> ContextInspectorResponse:
    if payload.merged_context or payload.merged_context_text or payload.world_context or payload.rag_snippets or payload.rag_hits:
        return await service.inspect_by_raw_context(payload)
    return await service.inspect_by_chapter(payload)
