from __future__ import annotations

from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class TemplateSubscores(BaseModel):
    """
    Multi-objective scalar subscores (0–100).
    """

    conflict: float = 0.0
    pattern: float = 0.0
    toon: float = 0.0
    ce: float = 0.0


class TemplateRankingResult(BaseModel):
    """
    Ranking output aligned with NS-RAG-046: exposes component scores, penalties, and trace.
    """

    template_id: str
    scene_type: Optional[str] = None
    score: float  # NS-RAG-044-C ConflictRanking-OutputSchema
    subscores: TemplateSubscores = Field(default_factory=TemplateSubscores)
    penalties: List[Dict[str, Any]] = Field(default_factory=list)
    trace: Dict[str, Any] = Field(default_factory=dict)
    conflict_trace: List[Dict[str, Any]] = Field(default_factory=list)
    source_refs: List[Dict[str, Any]] = Field(default_factory=list)
    weight_profile_id: Optional[str] = None
    degraded_reasons: List[str] = Field(default_factory=list)

    # TODO: deprecate once all downstream consumers switch to score/subscores/penalties (NS-RAG-044-C)
    total_score: float
    pattern_feature_score: float
    conflict_score: float
    quality_reliability_score: float
    context_match_score: float
    applied_penalties: List[Dict[str, Any]] = Field(default_factory=list)


__all__ = ["TemplateRankingResult", "TemplateSubscores"]
