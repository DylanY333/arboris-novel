from __future__ import annotations

from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class RagTraceExplain(BaseModel):
    vector_reason: Optional[str] = None
    keyword_reason: Optional[str] = None
    hybrid_formula: Optional[str] = None
    why_ranked_here: Optional[str] = None


class RagTraceResult(BaseModel):
    doc_id: str
    chunk_id: Optional[str] = None
    content: str
    vector_score: Optional[float] = None
    keyword_score: Optional[float] = None
    hybrid_score: Optional[float] = None
    rank: int
    metadata: Dict[str, Any] = Field(default_factory=dict)
    explain: Optional[RagTraceExplain] = None


class RagTraceRequest(BaseModel):
    query: str
    top_n: int = 8
    project_id: Optional[str] = None
    novel_id: Optional[str] = None


class RagTraceResponse(BaseModel):
    results: List[RagTraceResult] = Field(default_factory=list)
    debug: Dict[str, Any] = Field(default_factory=dict)

