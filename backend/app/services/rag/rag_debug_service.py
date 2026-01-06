from __future__ import annotations

import logging
import time
from typing import Dict, List, Optional, Sequence, Set

from fastapi import HTTPException, status

from ...schemas.rag_debug import RagTraceExplain, RagTraceRequest, RagTraceResponse, RagTraceResult
from app.validators.p4_author_visible_gate_v1 import (
    GateViolation,
    P4OutputEnvelope,
    apply_p4_author_visible_gates_v1,
)
from ..embedding_service import EmbeddingService, get_default_embedding_service
from ..vector_store_service import (
    DEFAULT_HYBRID_ALPHA,
    DEFAULT_HYBRID_BETA,
    DEFAULT_PROJECT_ID,
    RagSearchHit,
    VectorStoreService,
)

logger = logging.getLogger(__name__)


class RagDebugService:
    """RAG 搜尋追蹤：輸出 hybrid 分數拆解與排名原因。"""

    def __init__(
        self,
        *,
        embedding_service: Optional[EmbeddingService] = None,
        vector_store: Optional[VectorStoreService] = None,
        hybrid_alpha: float = DEFAULT_HYBRID_ALPHA,
        hybrid_beta: Optional[float] = None,
    ) -> None:
        self.embedding_service = embedding_service or get_default_embedding_service()
        self.vector_store = vector_store or VectorStoreService()
        self.hybrid_alpha = hybrid_alpha
        self.hybrid_beta = hybrid_beta if hybrid_beta is not None else max(0.0, 1.0 - hybrid_alpha)

    async def search_trace(self, payload: RagTraceRequest) -> RagTraceResponse:
        query = (payload.query or "").strip()
        project_id = payload.project_id or DEFAULT_PROJECT_ID
        novel_id = payload.novel_id
        top_n = max(payload.top_n or 0, 1)
        keyword = query
        query_terms = self.vector_store.tokenize(keyword)
        if not query:
            debug_info = {
                "backend": "sqlite",
                "query": query,
                "top_n": top_n,
                "hit_count": 0,
                "project_id": project_id,
                "novel_id": novel_id,
                "reason": "empty_query",
                "query_terms": query_terms or None,
                "alpha": self.hybrid_alpha,
                "beta": self.hybrid_beta,
            }
            return RagTraceResponse(results=[], debug=debug_info)

        start = time.perf_counter()
        query_embedding = await self.embedding_service.embed_text(query)
        hits = await self.vector_store.search_rag(
            query_embedding=query_embedding,
            project_id=project_id,
            novel_id=novel_id,
            top_k=top_n,
            keyword=keyword,
        )
        elapsed_ms = (time.perf_counter() - start) * 1000

        results = [self._to_trace(hit, idx + 1, len(hits), query_terms) for idx, hit in enumerate(hits)]
        debug_info = {
            "backend": "sqlite",
            "query": query,
            "top_n": top_n,
            "hit_count": len(results),
            "project_id": project_id,
            "novel_id": novel_id,
            "elapsed_ms": round(elapsed_ms, 4),
            "query_terms": query_terms or None,
            "alpha": self.hybrid_alpha,
            "beta": self.hybrid_beta,
        }
        return RagTraceResponse(results=results, debug=debug_info)

    def _to_trace(
        self, hit: RagSearchHit, rank: int, total_hits: int, query_terms: Sequence[str]
    ) -> RagTraceResult:
        hybrid_score = self.vector_store.compute_hybrid_score(
            hit.vector_score,
            hit.keyword_score,
            has_keyword=bool(query_terms),
            alpha=self.hybrid_alpha,
            beta=self.hybrid_beta,
        )
        explain = self._build_explain(
            hit=hit,
            rank=rank,
            total_hits=total_hits,
            query_terms=query_terms,
            hybrid_score=hybrid_score,
        )
        return RagTraceResult(
            doc_id=str(hit.document_id),
            chunk_id=str(hit.chunk_id) if hit.chunk_id is not None else None,
            content=hit.text,
            vector_score=hit.vector_score,
            keyword_score=hit.keyword_score,
            hybrid_score=hybrid_score,
            rank=rank,
            metadata=hit.metadata or {},
            explain=explain,
        )

    def _build_explain(
        self,
        *,
        hit: RagSearchHit,
        rank: int,
        total_hits: int,
        query_terms: Sequence[str],
        hybrid_score: float,
    ) -> RagTraceExplain:
        matched_terms = self._extract_matched_terms(hit.text, query_terms)
        vector_reason = f"cosine similarity -> {hit.vector_score:.4f}"
        if matched_terms:
            vector_reason += f" (contains {', '.join(sorted(matched_terms))})"

        if query_terms:
            keyword_reason = (
                f"keyword overlap -> {hit.keyword_score:.4f} (matched {', '.join(sorted(matched_terms)) or 'none'})"
            )
            hybrid_formula = (
                f"{self.hybrid_alpha:.2f}*{hit.vector_score:.4f}"
                f" + {self.hybrid_beta:.2f}*{hit.keyword_score:.4f}"
            )
        else:
            keyword_reason = "keyword match disabled (no query terms)"
            hybrid_formula = f"vector only -> {hit.vector_score:.4f}"

        why_ranked_here = f"Rank #{rank} of {total_hits} by hybrid_score {hybrid_score:.4f}"
        self._gate_author_visible_text(vector_reason)
        self._gate_author_visible_text(keyword_reason)
        self._gate_author_visible_text(hybrid_formula)
        self._gate_author_visible_text(why_ranked_here)
        return RagTraceExplain(
            vector_reason=vector_reason,
            keyword_reason=keyword_reason,
            hybrid_formula=hybrid_formula,
            why_ranked_here=why_ranked_here,
        )

    def _extract_matched_terms(self, content: str, query_terms: Sequence[str]) -> Set[str]:
        if not query_terms:
            return set()
        lowered = (content or "").lower()
        matched: Set[str] = set()
        for term in query_terms:
            normalized = term.lower()
            if normalized and normalized in lowered:
                matched.add(normalized)
        return matched

    def _gate_author_visible_text(self, text: str) -> None:
        try:
            apply_p4_author_visible_gates_v1(
                P4OutputEnvelope(
                    channel="explain",
                    text=text,
                    is_observation_only=True,
                    advice_mode=False,
                    author_confirmed=False,
                )
            )
        except GateViolation as exc:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="author_visible_gate_fail",
            ) from exc


__all__ = ["RagDebugService"]
