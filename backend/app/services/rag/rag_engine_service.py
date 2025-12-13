from __future__ import annotations

from typing import Any, Dict, Optional

from ..rag_engine_service import RagEngineService as LegacyRagEngineService
from ...schemas.rag import RAGSearchRequest
from ...schemas.rag_unified import RAGSearchResponseUnified
from .trace_debug_v3 import TraceBuilderV3


class RagEngineService(LegacyRagEngineService):
    """
    Thin wrapper over the legacy RagEngineService that adds Trace Debug v3 hooks.
    The underlying search behavior remains unchanged; trace collection is opt-in.
    """

    async def search(self, payload: RAGSearchRequest, debug: bool = False) -> RAGSearchResponseUnified:  # type: ignore[override]
        if not debug:
            return await super().search(payload)

        trace_builder = TraceBuilderV3()
        query_text = (payload.query or "").strip()
        filters = self._build_trace_filters(payload)
        page_size = max(getattr(payload, "page_size", None) or payload.top_k or 10, 1)
        trace_builder.record_query(query_text, filters, page_size)

        response = await super().search(payload)
        vector_scores: Dict[str, float] = {}
        keyword_scores: Dict[str, float] = {}
        hybrid_scores: Dict[str, float] = {}

        for hit in response.hits:
            doc_id = getattr(hit, "doc_id", None) or getattr(hit, "document_id", None)
            if not doc_id:
                continue
            doc_id_str = str(doc_id)
            vector = getattr(hit, "vector_score", None)
            if vector is None and getattr(hit, "scores", None):
                vector = getattr(hit.scores, "vector_score", None)
            if vector is not None:
                vector_scores[doc_id_str] = vector

            keyword = getattr(hit, "keyword_score", None)
            if keyword is None and getattr(hit, "scores", None):
                keyword = getattr(hit.scores, "keyword_score", None)
            if keyword is not None:
                keyword_scores[doc_id_str] = keyword

            hybrid = getattr(hit, "hybrid_score", None)
            if hybrid is None:
                hybrid = getattr(hit, "score", None)
            if hybrid is None and getattr(hit, "scores", None):
                hybrid = getattr(hit.scores, "hybrid_score", None)
            if hybrid is not None:
                hybrid_scores[doc_id_str] = hybrid

        trace_builder.record_vector_scores(vector_scores)
        trace_builder.record_keyword_scores(keyword_scores)
        trace_builder.compute_hybrid_trace(hybrid_scores)

        debug_info = dict(response.debug or {})
        debug_info["trace_v3"] = trace_builder.produce_trace()
        return response.model_copy(update={"debug": debug_info})

    @staticmethod
    def _build_trace_filters(payload: RAGSearchRequest) -> Dict[str, Any]:
        filters: Dict[str, Any] = {}
        if payload.project_id:
            filters["project_id"] = payload.project_id
        if payload.novel_id:
            filters["novel_id"] = payload.novel_id
        if payload.worldbook_filters:
            filters["worldbook_filters"] = payload.worldbook_filters.model_dump(exclude_none=True)
        if payload.worldbook_hints:
            filters["worldbook_hints"] = payload.worldbook_hints.model_dump(exclude_none=True)
        return filters


__all__ = ["RagEngineService"]
