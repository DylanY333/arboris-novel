from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from ...core.dependencies import get_current_user
from ...db.session import get_session
from ...schemas.rag_debug import RagTraceRequest, RagTraceResponse
from ...schemas.user import UserInDB
from ...services.rag.rag_debug_service import RagDebugService
from ...services.vector_store_service import VectorStoreService

router = APIRouter(prefix="/api/rag/debug", tags=["RAG Debug V3"])


_shared_vector_store = VectorStoreService()


def get_service(session: AsyncSession = Depends(get_session)) -> RagDebugService:
    return RagDebugService(embedding_service=None, vector_store=_shared_vector_store)


@router.post("/search_trace", response_model=RagTraceResponse)
async def rag_search_trace(
    payload: RagTraceRequest,
    service: RagDebugService = Depends(get_service),
    current_user: UserInDB = Depends(get_current_user),
) -> RagTraceResponse:
    return await service.search_trace(payload)

