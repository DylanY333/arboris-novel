from __future__ import annotations

from typing import Any, Dict, List, Optional, Union

from pydantic import BaseModel, Field

from .rag import RAGMetadata, RagMatchedTerm, RagScoreBreakdown


class RAGScoreUnified(BaseModel):
    """Unified scoring structure for a single RAG hit."""

    vector_score: Optional[float] = None
    keyword_score: Optional[float] = None
    hybrid_score: Optional[float] = None
    breakdown: Optional[RagScoreBreakdown] = None


class RAGHitUnified(BaseModel):
    """
    Unified RAG hit representation.

    Includes backward-compatible fields (`id`, `text`, `vector_score`, etc.) so
    legacy consumers can continue to read the response without breaking.
    """

    doc_id: str
    chunk_id: Optional[str] = None
    chunk_index: Optional[int] = None
    content: str
    scores: RAGScoreUnified = Field(default_factory=RAGScoreUnified)
    project_id: Optional[str] = None
    novel_id: Optional[str] = None
    metadata: Optional[Union[Dict[str, Any], RAGMetadata]] = None
    rank: Optional[int] = None
    matched_terms: Optional[List[RagMatchedTerm]] = None
    explain: Optional[Dict[str, Any]] = None

    # Backward compatibility fields (TODO: deprecate once all clients use doc_id/content/scores)
    id: Optional[str] = None
    document_id: Optional[str] = None
    text: Optional[str] = None
    score: Optional[float] = None
    hybrid_score: Optional[float] = None
    vector_score: Optional[float] = None
    keyword_score: Optional[float] = None
    score_breakdown: Optional[RagScoreBreakdown] = None


class RAGSearchResponseUnified(BaseModel):
    """Unified paginated response for RAG search/debug APIs."""

    hits: List[RAGHitUnified] = Field(default_factory=list)
    page: int = 1
    page_size: int = 10
    total: int = 0
    has_more: bool = False
    query: Optional[str] = None
    debug: Optional[Dict[str, Any]] = None
