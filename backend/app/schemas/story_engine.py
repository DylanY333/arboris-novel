from __future__ import annotations

from datetime import datetime
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, ConfigDict, Field
from .rag import RagSearchDebug, RagSearchHit
from .rag_author import AuthorRagHit, AuthorRagPatternGroup


class StoryEngineMeta(BaseModel):
    project_id: str
    novel_id: Optional[str] = None
    chapter_id: Optional[str] = None

    model_config = ConfigDict(extra="allow")


class StoryEngineCharacterStub(BaseModel):
    id: str
    name: str
    role: Optional[str] = None
    tags: Optional[List[str]] = None
    importance: Optional[float] = None


class StoryEngineRagSnippet(BaseModel):
    doc_id: str
    chunk_id: Optional[str] = None
    content: str
    vector_score: Optional[float] = None
    keyword_score: Optional[float] = None
    hybrid_score: Optional[float] = None
    metadata: Optional[Dict[str, Any]] = None


class StoryEngineGenerationSettings(BaseModel):
    model: Optional[str] = None
    temperature: float = 0.7
    top_p: float = 0.9
    max_tokens: Optional[int] = None


class ContextMergeSettings(BaseModel):
    rag_top_n: int = 5
    max_characters: Optional[int] = None
    max_worldbook_entities: Optional[int] = None
    strategy_version: str = "v1"

    model_config = ConfigDict(extra="allow")


class CharacterContextBlock(BaseModel):
    id: str
    name: str
    role: Optional[str] = None
    tags: Optional[List[str]] = None
    importance: Optional[float] = None
    profile_summary: Optional[str] = None
    citaf_signals: Optional[Dict[str, List[str]]] = None


class WorldbookContextBlock(BaseModel):
    id: str
    name: str
    entity_type: str
    summary: Optional[str] = None
    tags: Optional[List[str]] = None


class StoryContextBlock(BaseModel):
    chapter_id: Optional[str] = None
    outline_node_id: Optional[str] = None
    title: Optional[str] = None
    summary: Optional[str] = None
    notes: Optional[str] = None
    meta: Optional[Dict[str, Any]] = None

    model_config = ConfigDict(extra="allow")


class RagContextBlock(BaseModel):
    doc_id: str
    chunk_id: Optional[str] = None
    content: str
    vector_score: Optional[float] = None
    keyword_score: Optional[float] = None
    hybrid_score: Optional[float] = None
    metadata: Optional[Dict[str, Any]] = None


class MergedContext(BaseModel):
    characters: List[CharacterContextBlock] = Field(default_factory=list)
    worldbook: List[WorldbookContextBlock] = Field(default_factory=list)
    story: Optional[StoryContextBlock] = None
    rag: List[RagContextBlock] = Field(default_factory=list)
    meta: Optional[Dict[str, Any]] = None

    model_config = ConfigDict(extra="allow")


class WorldbookContextEntity(BaseModel):
    id: str
    name: Optional[str] = None
    entity_type: Optional[str] = None
    summary: Optional[str] = None
    tags: List[str] = Field(default_factory=list)
    ce_signals: Optional[Dict[str, Any]] = None
    relations: Optional[List[Dict[str, Any]]] = None
    source_refs: Optional[List[Dict[str, Any]]] = None

    model_config = ConfigDict(extra="allow")


class WorldbookContext(BaseModel):
    entities: List[WorldbookContextEntity] = Field(default_factory=list)
    relation_graph: List[Dict[str, Any]] = Field(default_factory=list)
    template_tags: List[str] = Field(default_factory=list)
    hints: Optional[Dict[str, Any]] = None
    selection_reason: Optional[str] = None
    source_refs: Optional[List[Dict[str, Any]]] = None
    budget: Optional[Dict[str, Any]] = None
    scope: Optional[str] = None

    model_config = ConfigDict(extra="allow")


class TemplateContext(BaseModel):
    template_id: str
    scene_type: Optional[str] = None
    beats: List[Dict[str, Any]] = Field(default_factory=list)
    emotional_valence: Optional[Dict[str, Any]] = None
    pattern_features: List[Dict[str, Any]] = Field(default_factory=list)
    source_refs: List[Dict[str, Any]] = Field(default_factory=list)
    quality_score: Optional[float] = None
    selection_reason: Optional[str] = None
    version: Optional[str] = None

    model_config = ConfigDict(extra="allow")


class PatternFeatureSignal(BaseModel):
    feature: str
    source: Optional[str] = None
    beat_index: Optional[int] = None
    weight: Optional[float] = None
    metadata: Optional[Dict[str, Any]] = None

    model_config = ConfigDict(extra="allow")


class OrchestratorContext(BaseModel):
    rag_hits: List[AuthorRagHit] = Field(default_factory=list)
    query_plan: List[Dict[str, Any]] = Field(default_factory=list)
    template_candidates: List[TemplateContext] = Field(default_factory=list)
    groups: List[AuthorRagPatternGroup] = Field(default_factory=list)
    auto_rag_trace: Optional[Dict[str, Any]] = None
    merged_context_summary: Optional[str] = None
    ce_metadata: Optional[Dict[str, Any]] = None

    model_config = ConfigDict(extra="allow")


class StoryEnginePayload(BaseModel):
    meta: StoryEngineMeta
    character_team: List[StoryEngineCharacterStub]
    merged_context_text: Optional[str] = None
    merged_context: Optional[MergedContext] = None
    rag_snippets: List[StoryEngineRagSnippet] = Field(default_factory=list)
    generation_settings: StoryEngineGenerationSettings


class StoryEnginePayloadV3(BaseModel):
    meta: StoryEngineMeta
    scene_type: Optional[str] = None
    template_context: Optional[TemplateContext] = None
    worldbook_context: Optional[WorldbookContext] = None
    toon_scene_structure: Optional[Dict[str, Any]] = None
    pattern_feature_context: List[PatternFeatureSignal] = Field(default_factory=list)
    orchestrator_context: Optional[OrchestratorContext] = None
    evaluator_context: Optional[Dict[str, Any]] = None
    merged_context: Optional[MergedContext] = None
    merged_context_text: Optional[str] = None
    generation_settings: Optional[StoryEngineGenerationSettings] = None

    model_config = ConfigDict(extra="allow")


class StylePrefs(BaseModel):
    tone: Optional[str] = None
    length: Optional[str] = None


class OutlineNode(BaseModel):
    id: str
    title: str
    summary: Optional[str] = None


class OutlineRequest(BaseModel):
    project_id: Optional[str] = None
    novel_id: Optional[str] = None
    idea: str
    genre: Optional[str] = None
    target_lang: Optional[str] = Field(default="zh-CN")
    style_prefs: Optional[StylePrefs] = None
    use_rag: bool = False
    rag_top_k: int = 5
    meta: Optional[Dict[str, Any]] = None
    generation_settings: Optional[StoryEngineGenerationSettings] = None


class OutlineResponse(BaseModel):
    outline_id: str
    outline: List[OutlineNode]
    created_at: datetime
    meta: dict[str, Any] = Field(default_factory=dict)
    rag_hits: Optional[List[RagSearchHit]] = None
    rag_debug: Optional[RagSearchDebug] = None
    payload_debug: Optional[Dict[str, Any]] = None
    payload_v2: Optional[StoryEnginePayload] = None
    generation_settings: Optional[StoryEngineGenerationSettings] = None


class ChapterRequest(BaseModel):
    project_id: Optional[str] = None
    novel_id: Optional[str] = None
    chapter_id: Optional[str] = None
    outline_node_id: Optional[str] = None
    chapter_brief: Optional[str] = None
    target_lang: Optional[str] = Field(default="zh-CN")
    style_prefs: Optional[StylePrefs] = None
    use_rag: bool = False
    rag_top_k: int = 5
    meta: Optional[Dict[str, Any]] = None
    generation_settings: Optional[StoryEngineGenerationSettings] = None


class ChapterResponse(BaseModel):
    chapter_id: str
    text: str
    created_at: datetime
    meta: dict[str, Any] = Field(default_factory=dict)
    rag_hits: Optional[List[RagSearchHit]] = None
    rag_debug: Optional[RagSearchDebug] = None
    payload_debug: Optional[Dict[str, Any]] = None
    payload_v2: Optional[StoryEnginePayload] = None
    payload_v3: Optional[StoryEnginePayloadV3] = None
    generation_settings: Optional[StoryEngineGenerationSettings] = None


class PolishRequest(BaseModel):
    project_id: Optional[str] = None
    novel_id: Optional[str] = None
    chapter_id: Optional[str] = None
    text: str
    target_lang: Optional[str] = Field(default="zh-CN")
    style_prefs: Optional[StylePrefs] = None


class PolishResponse(BaseModel):
    text: str
    created_at: datetime
    meta: dict[str, Any]
    payload_debug: Optional[Dict[str, Any]] = None


class WorldbuildRequest(BaseModel):
    project_id: Optional[str] = None
    seed: str
    framework: Optional[str] = None
    target_lang: Optional[str] = Field(default="zh-CN")
    style_prefs: Optional[StylePrefs] = None


class WorldbuildResponse(BaseModel):
    world_schema: dict[str, Any]
    created_at: datetime
    meta: dict[str, Any]
    payload_debug: Optional[Dict[str, Any]] = None


class BrainstormRequest(BaseModel):
    project_id: Optional[str] = None
    brief: str
    count: int = 3
    variety: Optional[str] = None
    target_lang: Optional[str] = Field(default="zh-CN")


class BrainstormIdea(BaseModel):
    title: str
    hook: Optional[str] = None


class BrainstormResponse(BaseModel):
    ideas: List[BrainstormIdea]
    created_at: datetime
    meta: dict[str, Any]
    payload_debug: Optional[Dict[str, Any]] = None


class EvalRequest(BaseModel):
    project_id: Optional[str] = None
    novel_id: Optional[str] = None
    chapter_id: Optional[str] = None
    text: str
    metrics: List[str] = Field(default_factory=lambda: ["pacing", "conflict"])
    target_lang: Optional[str] = Field(default="zh-CN")


class EvalResponse(BaseModel):
    scores: dict[str, float]
    suggestions: List[str]
    created_at: datetime
    meta: dict[str, Any] = Field(default_factory=dict)
    payload_debug: Optional[Dict[str, Any]] = None


class DebugPayloadResponse(BaseModel):
    payload: Dict[str, Any]
    generation_settings: Optional[StoryEngineGenerationSettings] = None


class ContextInspectorRequest(BaseModel):
    project_id: str
    novel_id: Optional[str] = None
    chapter_id: Optional[str] = None
    outline_node_id: Optional[str] = None
    chapter_brief: Optional[str] = None
    target_lang: Optional[str] = Field(default="zh-CN")
    meta: Optional[Dict[str, Any]] = None
    use_rag: bool = True
    rag_top_k: int = 5
    rag_hits: Optional[List[RagSearchHit]] = None
    rag_snippets: Optional[List[StoryEngineRagSnippet]] = None
    merged_context: Optional[MergedContext] = None
    merged_context_text: Optional[str] = None
    world_context: Optional[Dict[str, Any]] = None
    generation_settings: Optional[StoryEngineGenerationSettings] = None
    merge_settings: Optional[ContextMergeSettings] = None


class ContextInspectorResponse(BaseModel):
    merged_context: Optional[MergedContext] = None
    merged_context_text: Optional[str] = None
    characters: List[CharacterContextBlock] = Field(default_factory=list)
    worldbook: List[WorldbookContextBlock] = Field(default_factory=list)
    story: Optional[StoryContextBlock] = None
    rag: List[RagContextBlock] = Field(default_factory=list)
    rag_snippets: List[StoryEngineRagSnippet] = Field(default_factory=list)
    meta: Dict[str, Any] = Field(default_factory=dict)
