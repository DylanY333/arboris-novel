from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from ...core.dependencies import get_current_user
from ...db.session import get_session
from ...schemas.user import UserInDB
from ...schemas.story_engine import (
    OutlineRequest,
    OutlineResponse,
    ChapterRequest,
    ChapterResponse,
    PolishRequest,
    PolishResponse,
    WorldbuildRequest,
    WorldbuildResponse,
    BrainstormRequest,
    BrainstormResponse,
    EvalRequest,
    EvalResponse,
    DebugPayloadResponse,
    StoryEngineGenerationSettings,
)
from ...models.rag_snippet_models import RagPayloadResponse
from ...services.story_rag_service import get_default_story_rag_service
from ...services.story_engine_service import StoryEngineService

router = APIRouter(prefix="/api/story", tags=["StoryEngine"])


def get_service(session: AsyncSession = Depends(get_session)) -> StoryEngineService:
    return StoryEngineService(session)


@router.post("/outline", response_model=OutlineResponse, response_model_exclude_none=True)
async def generate_outline(
    payload: OutlineRequest,
    service: StoryEngineService = Depends(get_service),
    current_user: UserInDB = Depends(get_current_user),
) -> OutlineResponse:
    return await service.generate_outline(payload)


@router.post("/chapter", response_model=ChapterResponse, response_model_exclude_none=True)
async def generate_chapter(
    payload: ChapterRequest,
    service: StoryEngineService = Depends(get_service),
    current_user: UserInDB = Depends(get_current_user),
) -> ChapterResponse:
    return await service.generate_chapter(payload)


@router.post("/polish", response_model=PolishResponse, response_model_exclude_none=True)
async def polish_text(
    payload: PolishRequest,
    service: StoryEngineService = Depends(get_service),
    current_user: UserInDB = Depends(get_current_user),
) -> PolishResponse:
    return await service.polish_text(payload)


@router.post("/worldbuild", response_model=WorldbuildResponse, response_model_exclude_none=True)
async def worldbuild(
    payload: WorldbuildRequest,
    service: StoryEngineService = Depends(get_service),
    current_user: UserInDB = Depends(get_current_user),
) -> WorldbuildResponse:
    return await service.worldbuild(payload)


@router.post("/brainstorm", response_model=BrainstormResponse, response_model_exclude_none=True)
async def brainstorm(
    payload: BrainstormRequest,
    service: StoryEngineService = Depends(get_service),
    current_user: UserInDB = Depends(get_current_user),
) -> BrainstormResponse:
    return await service.brainstorm(payload)


@router.post("/eval", response_model=EvalResponse, response_model_exclude_none=True)
async def evaluate(
    payload: EvalRequest,
    service: StoryEngineService = Depends(get_service),
    current_user: UserInDB = Depends(get_current_user),
) -> EvalResponse:
    return await service.evaluate(payload)


@router.post("/debug/payload", response_model=DebugPayloadResponse)
async def debug_payload(
    payload: ChapterRequest,
    service: StoryEngineService = Depends(get_service),
    current_user: UserInDB = Depends(get_current_user),
) -> DebugPayloadResponse:
    llm_payload = await service.build_chapter_payload(payload)
    gen_settings_raw = llm_payload.get("generation_settings") if isinstance(llm_payload, dict) else None
    gen_settings = (
        StoryEngineGenerationSettings.model_validate(gen_settings_raw) if isinstance(gen_settings_raw, dict) else None
    )
    return DebugPayloadResponse(payload=llm_payload, generation_settings=gen_settings)


@router.post("/rag-payload", response_model=RagPayloadResponse)
async def build_rag_payload(
    payload: ChapterRequest,
    current_user: UserInDB = Depends(get_current_user),
) -> RagPayloadResponse:
    """
    以 chapter_brief / idea 作為查詢，取得 rag_snippets，並包裝 payload。
    """
    story_rag = get_default_story_rag_service()
    user_prompt = payload.chapter_brief or payload.idea or ""
    rag_payload = await story_rag.build_story_payload_with_rag(
        user_prompt=user_prompt,
        rag_top_k=5,
        base_payload={"user_prompt": user_prompt},
    )
    return RagPayloadResponse(
        user_prompt=rag_payload.get("user_prompt", ""),
        rag_snippets=rag_payload.get("rag_snippets", []),
        base_payload=rag_payload,
    )
