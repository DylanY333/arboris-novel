from __future__ import annotations

from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class SweepConfig(BaseModel):
    """Sweep configuration for surface sampling."""

    param: str
    start: float
    end: float
    step: float
    unit: Optional[str] = None


class RankingDocScore(BaseModel):
    """Minimal ranking signal for a document."""

    doc_id: str
    vector_score: float
    keyword_score: float
    hybrid_score: Optional[float] = None
    rank: Optional[int] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)


class SurfacePoint(BaseModel):
    x: float
    score: float
    hit_ratio: Optional[float] = None


class VectorSurface(BaseModel):
    param: str
    sweep: SweepConfig
    points: List[SurfacePoint] = Field(default_factory=list)


class KeywordSurface(BaseModel):
    param: str
    sweep: SweepConfig
    points: List[SurfacePoint] = Field(default_factory=list)


class HybridDocScore(BaseModel):
    doc_id: str
    score: float
    rank: Optional[int] = None


class HybridSurfaceCell(BaseModel):
    alpha: float
    beta: float
    scores: List[HybridDocScore] = Field(default_factory=list)
    hit_at_k: Optional[float] = None


class RankingSurfaces(BaseModel):
    vector: List[VectorSurface] = Field(default_factory=list)
    keyword: List[KeywordSurface] = Field(default_factory=list)
    hybrid: List[HybridSurfaceCell] = Field(default_factory=list)


class ScoreSnapshot(BaseModel):
    vector: Optional[float] = None
    keyword: Optional[float] = None
    hybrid: Optional[float] = None


class MovementDelta(BaseModel):
    direction: str
    delta_rank: Optional[int] = None
    delta_score: Optional[float] = None
    trajectory: Optional[List[int]] = None


class RankingMovement(BaseModel):
    doc_id: str
    rank_before: Optional[int] = None
    rank_after: Optional[int] = None
    score_before: ScoreSnapshot = Field(default_factory=ScoreSnapshot)
    score_after: ScoreSnapshot = Field(default_factory=ScoreSnapshot)
    movement: MovementDelta


class AlphaBetaOptimum(BaseModel):
    alpha: float
    beta: float
    metric: str
    value: float


class RankingAggregates(BaseModel):
    stability_index: float = 0.0
    swap_count: int = 0
    alpha_beta_optima: List[AlphaBetaOptimum] = Field(default_factory=list)


class RankingSurfaceAnalysis(BaseModel):
    query_id: Optional[str] = None
    query_text: str
    stage: Optional[str] = None
    surfaces: RankingSurfaces = Field(default_factory=RankingSurfaces)
    ranking_trace: List[RankingMovement] = Field(default_factory=list)
    aggregates: RankingAggregates = Field(default_factory=RankingAggregates)
    sweep_config: Dict[str, Any] = Field(default_factory=dict)


__all__ = [
    "AlphaBetaOptimum",
    "HybridDocScore",
    "HybridSurfaceCell",
    "KeywordSurface",
    "MovementDelta",
    "RankingAggregates",
    "RankingDocScore",
    "RankingMovement",
    "RankingSurfaceAnalysis",
    "RankingSurfaces",
    "ScoreSnapshot",
    "SurfacePoint",
    "SweepConfig",
    "VectorSurface",
]
