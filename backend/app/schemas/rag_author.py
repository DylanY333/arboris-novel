from __future__ import annotations

from enum import Enum
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field

from .scene_evaluator import SceneEvaluationResult


class SceneType(str, Enum):
    INTRO = "intro"
    CONFRONTATION = "confrontation"
    REVERSAL = "reversal"
    CONFESSION = "confession"
    WORKPLACE_HUMILIATION = "workplace_humiliation"
    COURTROOM_BATTLE = "courtroom_battle"
    FAMILY_CONFLICT = "family_conflict"
    HEIST = "heist"
    REUNION = "reunion"
    TRIAL = "trial"
    RESOLUTION = "resolution"


class AuthorSceneTone(str, Enum):
    LIGHT = "light"
    SERIOUS = "serious"
    DARK = "dark"
    COMIC = "comic"
    HIGH_DRAMA = "high_drama"
    TENDER = "tender"
    CYNICAL = "cynical"


class AuthorSceneRequest(BaseModel):
    project_id: str
    novel_id: Optional[str] = None
    chapter_id: Optional[str] = None
    scene_type: Optional[str] = None
    tone: Optional[str] = None
    stakes_level: Optional[int] = Field(default=None, ge=1, le=5)
    outline_node_brief: Optional[str] = None
    focus_characters: List[str] = Field(default_factory=list)
    world_tags: List[str] = Field(default_factory=list)
    max_results: int = 20
    per_query_top_k: int = 16
    min_score: float = 0.0


class AuthorRagHit(BaseModel):
    doc_id: str
    chunk_id: Optional[str] = None
    chunk_index: Optional[int] = None
    content: str
    vector_score: Optional[float] = None
    keyword_score: Optional[float] = None
    hybrid_score: Optional[float] = None
    rerank_score: Optional[float] = None
    source_query_label: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None


class AuthorRagPatternGroup(BaseModel):
    id: str
    label: str
    description: Optional[str] = None
    hits: List[AuthorRagHit] = Field(default_factory=list)
    suggested_usage: Optional[str] = None


class AuthorSceneRagResult(BaseModel):
    project_id: str
    novel_id: Optional[str] = None
    chapter_id: Optional[str] = None
    scene_type: Optional[str] = None
    query_plan: List[Dict[str, Any]] = Field(default_factory=list)
    raw_hits: List[AuthorRagHit] = Field(default_factory=list)
    groups: List[AuthorRagPatternGroup] = Field(default_factory=list)


class AuthorTemplateBlock(BaseModel):
    template_id: str
    scene_type: Optional[str] = None
    beats: List[Dict[str, Any]] = Field(default_factory=list)
    emotional_valence: Optional[Dict[str, Any]] = None
    pattern_features: List[Dict[str, Any]] = Field(default_factory=list)
    source_refs: List[Dict[str, Any]] = Field(default_factory=list)
    quality_score: Optional[float] = None
    selection_reason: Optional[str] = None


class RagAuthorSceneV2Request(BaseModel):
    project_id: str
    novel_id: Optional[str] = None
    chapter_id: Optional[str] = None
    scene_type: Optional[str] = None
    tone: Optional[str] = None
    stakes_level: Optional[int] = Field(default=None, ge=1, le=5)
    outline_node_brief: Optional[str] = None
    focus_characters: List[str] = Field(default_factory=list)
    world_tags: List[str] = Field(default_factory=list)
    pattern_features: List[str] = Field(default_factory=list)
    ce_metadata: Optional[Dict[str, Any]] = None
    max_results: int = 12
    per_query_top_k: int = 12
    min_score: float = 0.0


class RagAuthorSceneV2Response(BaseModel):
    project_id: str
    novel_id: Optional[str] = None
    chapter_id: Optional[str] = None
    scene_type: Optional[str] = None
    template: Optional[AuthorTemplateBlock] = None
    pattern_features: List[str] = Field(default_factory=list)
    hits: List[AuthorRagHit] = Field(default_factory=list)
    query_plan: List[Dict[str, Any]] = Field(default_factory=list)
    groups: List[AuthorRagPatternGroup] = Field(default_factory=list)
    ce_metadata: Optional[Dict[str, Any]] = None


class IntentSignals(BaseModel):
    tone: Optional[str] = None
    tension_curve: Optional[str] = None
    pacing_expectation: Optional[str] = None
    emotional_arc: Optional[str] = None


class PatternFitSignal(BaseModel):
    pattern_fit_score: float
    subscores: Dict[str, float] = Field(default_factory=dict)
    penalties: List[Dict[str, Any]] = Field(default_factory=list)
    beat_alignment_map: Optional[Dict[str, Any]] = None
    feature_coverage: Optional[Dict[str, Any]] = None
    mode: Optional[str] = None


class OrchestratorV3Candidate(BaseModel):
    template_id: str
    scene_type: Optional[str] = None
    total_score: float
    template_rank_score: float
    intent_match_score: float
    fit_score: float
    evaluator_feedback_score: float
    retrieval_support_score: float
    penalties: List[Dict[str, Any]] = Field(default_factory=list)
    selection_reason: Optional[str] = None
    beats: List[Dict[str, Any]] = Field(default_factory=list)
    emotional_valence: Optional[Dict[str, Any]] = None
    pattern_features: List[Dict[str, Any]] = Field(default_factory=list)
    source_refs: List[Dict[str, Any]] = Field(default_factory=list)
    trace: Dict[str, Any] = Field(default_factory=dict)


class OrchestratorV3Iteration(BaseModel):
    iteration_id: str
    intent: IntentSignals
    evaluator_mode: Optional[str] = None
    penalties_applied: List[Dict[str, Any]] = Field(default_factory=list)
    candidates: List[OrchestratorV3Candidate] = Field(default_factory=list)
    rejection_reasons: List[str] = Field(default_factory=list)
    inputs: Dict[str, Any] = Field(default_factory=dict)


class AuthorOrchestratorV3Context(BaseModel):
    rag_hits: List[AuthorRagHit] = Field(default_factory=list)
    query_plan: List[Dict[str, Any]] = Field(default_factory=list)
    template_candidates: List[OrchestratorV3Candidate] = Field(default_factory=list)
    groups: List[AuthorRagPatternGroup] = Field(default_factory=list)
    iterations: List[OrchestratorV3Iteration] = Field(default_factory=list)
    intent: Optional[IntentSignals] = None
    evaluator_context: Optional[Dict[str, Any]] = None
    pattern_fit: Optional[PatternFitSignal] = None
    # SSOT warning carrier for NS-RAG-018 (Delta2); append-only; do not rename/path-shift.
    # Required keys: code, message, group_key, item_id; optional: severity, hint.
    warnings: Optional[List[Dict[str, Any]]] = None
    # Debug/trace only; trace-off responses should omit this (service controls no-op); no timestamps/uuids allowed.
    decision_trace: Optional[Dict[str, Any]] = None


class RagAuthorSceneV3Request(BaseModel):
    project_id: str
    novel_id: Optional[str] = None
    chapter_id: Optional[str] = None
    scene_type: Optional[str] = None
    tone: Optional[str] = None
    tension_curve: Optional[str] = None
    pacing_expectation: Optional[str] = None
    emotional_arc: Optional[str] = None
    outline_node_brief: Optional[str] = None
    focus_characters: List[str] = Field(default_factory=list)
    world_tags: List[str] = Field(default_factory=list)
    stakes_level: Optional[int] = Field(default=None, ge=1, le=5)
    pattern_features: List[str] = Field(default_factory=list)
    templates: List[AuthorTemplateBlock] = Field(default_factory=list)
    evaluator_result: Optional[SceneEvaluationResult] = None
    pattern_fit: Optional[PatternFitSignal] = None
    rag_hits: List[AuthorRagHit] = Field(default_factory=list)
    max_results: int = 12
    per_query_top_k: int = 12
    min_score: float = 0.0


class RagAuthorSceneV3Response(BaseModel):
    project_id: str
    novel_id: Optional[str] = None
    chapter_id: Optional[str] = None
    scene_type: Optional[str] = None
    template_candidates: List[OrchestratorV3Candidate] = Field(default_factory=list)
    rag_hits: List[AuthorRagHit] = Field(default_factory=list)
    query_plan: List[Dict[str, Any]] = Field(default_factory=list)
    groups: List[AuthorRagPatternGroup] = Field(default_factory=list)
    orchestrator_context: Optional[AuthorOrchestratorV3Context] = None
