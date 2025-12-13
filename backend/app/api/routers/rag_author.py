from __future__ import annotations

from fastapi import APIRouter, Depends

from ...core.dependencies import get_current_user
from ...schemas.rag_author import (
    AuthorSceneRagResult,
    AuthorSceneRequest,
    RagAuthorSceneV2Request,
    RagAuthorSceneV2Response,
    RagAuthorSceneV3Request,
    RagAuthorSceneV3Response,
)
from ...schemas.user import UserInDB
from ...services.rag.author_orchestrator_service import AuthorRagOrchestratorService
from ...services.rag.author_orchestrator_v2 import AuthorOrchestratorV2Service
from ...services.rag.orchestrator_v3_service import AuthorOrchestratorV3Service

router = APIRouter(prefix="/api/rag/author", tags=["RAG Author Orchestrator"])


def get_service() -> AuthorRagOrchestratorService:
    return AuthorRagOrchestratorService()


def get_service_v2() -> AuthorOrchestratorV2Service:
    return AuthorOrchestratorV2Service()


def get_service_v3() -> AuthorOrchestratorV3Service:
    return AuthorOrchestratorV3Service()


@router.post("/scene", response_model=AuthorSceneRagResult)
async def run_author_scene(
    payload: AuthorSceneRequest,
    service: AuthorRagOrchestratorService = Depends(get_service),
    current_user: UserInDB = Depends(get_current_user),
) -> AuthorSceneRagResult:
    return await service.run_scene(payload)


@router.post("/scene/v2", response_model=RagAuthorSceneV2Response)
async def run_author_scene_v2(
    payload: RagAuthorSceneV2Request,
    service: AuthorOrchestratorV2Service = Depends(get_service_v2),
    current_user: UserInDB = Depends(get_current_user),
) -> RagAuthorSceneV2Response:
    return await service.run_scene(payload)


@router.post("/scene/v3", response_model=RagAuthorSceneV3Response)
async def run_author_scene_v3(
    payload: RagAuthorSceneV3Request,
    service: AuthorOrchestratorV3Service = Depends(get_service_v3),
    current_user: UserInDB = Depends(get_current_user),
) -> RagAuthorSceneV3Response:
    return await service.run_scene(payload)
