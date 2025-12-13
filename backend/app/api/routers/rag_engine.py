from __future__ import annotations

import logging
from typing import List, Optional

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from ...core.dependencies import get_current_user
from ...db.session import get_session
from ...schemas.rag import (
    IngestDocument,
    IngestionReport,
    RAGHealthResponse,
    RAGSearchRequest,
    RAGIndexSummaryResponse,
    RAGIndexClearRequest,
    RAGIndexClearResponse,
)
from ...schemas.rag_unified import RAGSearchResponseUnified
from ...schemas.user import UserInDB
from ...services.rag_engine_service import RagEngineService
from ...services.rag.ingest_pipeline import run_ingest_pipeline  # NS-RAG-004-TEST
from ...services.vector_store_service import DEFAULT_PROJECT_ID, VectorStoreService

router = APIRouter(prefix="/api/rag", tags=["RAG"])
logger = logging.getLogger(__name__)


def get_service(session: AsyncSession = Depends(get_session)) -> RagEngineService:
    return RagEngineService(session=session, vector_store=_shared_vector_store)


_shared_vector_store = VectorStoreService()

@router.get("/health", response_model=RAGHealthResponse)
async def rag_health(
    project_id: Optional[str] = None,
    novel_id: Optional[str] = None,
    current_user: UserInDB = Depends(get_current_user),
) -> RAGHealthResponse:
    """
    Minimal health endpoint for RAG.
    """
    target_project = project_id or DEFAULT_PROJECT_ID
    stats = await _shared_vector_store.get_project_index_summary(target_project, novel_id)
    summary = await _shared_vector_store.get_rag_stats()
    return RAGHealthResponse(
        enabled=True,
        backend="sqlite",
        project_id=target_project,
        novel_id=novel_id,
        vector_index_rows=stats.get("rows"),
        path=summary.get("path") if isinstance(summary, dict) else None,  # type: ignore[arg-type]
    )


@router.post("/search", response_model=RAGSearchResponseUnified)
async def search_rag(
    payload: RAGSearchRequest,
    service: RagEngineService = Depends(get_service),
    current_user: UserInDB = Depends(get_current_user),
) -> RAGSearchResponseUnified:
    return await service.search(payload)


@router.post("/search/debug", response_model=RAGSearchResponseUnified)
async def search_rag_debug(
    payload: RAGSearchRequest,
    service: RagEngineService = Depends(get_service),
    current_user: UserInDB = Depends(get_current_user),
) -> RAGSearchResponseUnified:
    return await service.search_debug(payload)


@router.post("/ingest", response_model=IngestionReport)
async def ingest_rag(
    documents: List[IngestDocument],
    project_id: str = DEFAULT_PROJECT_ID,
    novel_id: Optional[str] = None,
    current_user: UserInDB = Depends(get_current_user),
) -> IngestionReport:
    """
    新版 RAG ingestion：接受多文件，批次 chunk / 去重 / 快取。
    # NS-RAG-004-TEST
    """
    if not documents:
        return IngestionReport(
            total_documents=0,
            total_chunks=0,
            total_embedded=0,
            total_from_cache=0,
            total_skipped_duplicate=0,
            documents=[],
            success=True,
            project_id=project_id or DEFAULT_PROJECT_ID,
            novel_id=novel_id,
        )

    try:
        report = await run_ingest_pipeline(documents, project_id=project_id, novel_id=novel_id)
        report.success = True
        return report
    except Exception as exc:
        logger.exception("RAG ingestion failed: %s", exc)
        return IngestionReport(
            total_documents=len(documents),
            total_chunks=0,
            total_embedded=0,
            total_from_cache=0,
            total_skipped_duplicate=0,
            documents=[],
            success=False,
            error=str(exc),
        )


@router.get("/index/summary", response_model=RAGIndexSummaryResponse)
async def rag_index_summary(
    project_id: Optional[str] = None,
    current_user: UserInDB = Depends(get_current_user),
) -> RAGIndexSummaryResponse:
    """
    RAG index 概況：總行數、檔案大小、按 project 分佈。
    """
    summary = await _shared_vector_store.get_rag_index_summary(project_id or None)
    return RAGIndexSummaryResponse(**summary, extra={})


@router.post("/index/clear", response_model=RAGIndexClearResponse)
async def rag_index_clear(
    payload: RAGIndexClearRequest,
    current_user: UserInDB = Depends(get_current_user),
) -> RAGIndexClearResponse:
    """
    ⚠️ 破壞性操作：清除指定 project 的 RAG 向量，僅供開發/維運使用。
    """
    target_project = payload.project_id or DEFAULT_PROJECT_ID
    cleared = await _shared_vector_store.clear_rag_index(target_project, payload.novel_id)
    return RAGIndexClearResponse(cleared_rows=cleared, project_id=target_project, novel_id=payload.novel_id)
