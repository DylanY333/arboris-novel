from __future__ import annotations

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from ...core.dependencies import get_current_user
from ...db.session import get_session
from ...schemas.user import UserInDB
from ...services.chapter_context_service import ChapterContextService
from ...services.llm_service import LLMService
from ...services.vector_store_service import VectorStoreService

router = APIRouter(prefix="/api/context", tags=["Context"])


def get_context_service(
    session: AsyncSession = Depends(get_session),
) -> ChapterContextService:
    llm = LLMService(session)
    vector = VectorStoreService(session)
    return ChapterContextService(llm_service=llm, vector_store=vector)


@router.get("/packet")
async def get_context_packet(
    project_id: str = Query(...),
    query: str = Query(..., description="用於檢索的摘要/提示"),
    top_k_chunks: int = Query(5),
    top_k_summaries: int = Query(5),
    service: ChapterContextService = Depends(get_context_service),
    current_user: UserInDB = Depends(get_current_user),
):
    """
    回傳上下文包的占位端點。
    後續會加入 MMR/SCQA/Anchor 等治理策略，目前僅返回 RAG 檢索結果。
    """
    # TODO: 驗證 project 所屬者後，再開放檢索
    packet = await service.build_context_packet(
        project_id=project_id,
        query_text=query,
        user_id=current_user.id,
        top_k_chunks=top_k_chunks,
        top_k_summaries=top_k_summaries,
    )
    return {"project_id": project_id, "packet": packet}
