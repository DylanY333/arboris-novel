from __future__ import annotations

from datetime import datetime
from typing import List, Literal, Optional

from pydantic import BaseModel, Field


class WorldSeed(BaseModel):
    energy: str
    religion: str
    politics: str
    climate: str
    technology: str
    time_rules: str


class Archetype(BaseModel):
    name: str
    motivation: str
    flaw: str
    trauma: str
    arc_start: str


class SkillBranch(BaseModel):
    name: str
    cost: str
    unlock: str
    counter: str


class SkillTree(BaseModel):
    core_system: str
    branches: List[SkillBranch]


class GeoAsset(BaseModel):
    name: str
    description: str
    symbolism: str
    hazards: str


class Artifact(BaseModel):
    name: str
    origin: str
    ability: str
    limitation: str


class Faction(BaseModel):
    name: str
    doctrine: str
    goal: str
    weakness: str


class InspirationGenerateRequest(BaseModel):
    project_id: Optional[str] = Field(default=None, description="如指定則記錄 Token 用量")
    seed_text: str = Field(..., description="一句概念或靈感")
    scope: Literal["world", "character", "skill", "item", "geo", "faction"] = "world"
    strictness: float = Field(default=0.5, ge=0.0, le=1.0)
    tags: List[str] = Field(default_factory=list)
    context: Optional[str] = Field(default=None, description="可選，附加背景")
    persona: Optional[str] = Field(default=None, description="人格/MBTI 標籤")
    include_resources: bool = Field(default=True, description="是否注入資源庫摘要")
    include_materials: bool = Field(default=True, description="是否注入素材庫摘要")


class InspirationDraft(BaseModel):
    seed_text: str
    scope: str
    strictness: float
    world_seed: WorldSeed
    archetypes: List[Archetype]
    skill_tree: SkillTree
    geo_assets: List[GeoAsset]
    artifacts: List[Artifact]
    factions: List[Faction]
    generated_at: datetime
    persona: Optional[str] = None
    resource_context: Optional[List[dict]] = None
    material_context: Optional[List[dict]] = None


class InspirationEvaluateRequest(BaseModel):
    seed_text: str
    scope: Optional[str] = None
    summary: Optional[str] = None
    project_id: Optional[str] = Field(default=None, description="可選，用於追蹤評估記錄")


class IdeaEvaluation(BaseModel):
    novelty: float
    consistency: float
    coherence: float
    usability: float
    comments: List[str] = Field(default_factory=list)
    decided_by_council: bool = False
    suggested_action: Optional[str] = None


class InspirationAdoptRequest(BaseModel):
    project_id: str
    draft: InspirationDraft


class CreativeNodeRead(BaseModel):
    id: int
    project_id: str
    name: str
    type: str
    summary: Optional[str] = None
    payload_json: Optional[dict] = None
    version: int
    parent_id: Optional[int] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class CreativeEdgeRead(BaseModel):
    id: int
    project_id: str
    src_id: int
    dst_id: int
    rel: str
    weight: Optional[float] = None
    note: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


class CreativeBranchRequest(BaseModel):
    project_id: str
    node_id: int
    name: Optional[str] = Field(default=None, description="未提供時沿用原節點名稱")
    summary: Optional[str] = None
    payload_json: Optional[dict] = Field(default=None, description="若未提供則繼承原始 payload")


class CreativeEdgeLinkRequest(BaseModel):
    project_id: str
    src_id: int
    dst_id: int
    rel: str
    weight: Optional[float] = Field(default=None, ge=0.0)
    note: Optional[str] = None


class CreativeGraphResponse(BaseModel):
    nodes: List[CreativeNodeRead]
    edges: List[CreativeEdgeRead]


class IdeaEvaluationRecordRead(IdeaEvaluation):
    id: int
    project_id: str
    node_id: Optional[int] = None
    created_at: datetime

    class Config:
        from_attributes = True


# ------ v1.5：靈感捕捉與拆書 ------
class HighlightNode(BaseModel):
    id: Optional[int] = None
    inspiration_id: Optional[int] = None
    project_id: Optional[str] = None
    chapter_id: Optional[int] = None
    type: str
    text: str
    strength: Optional[float] = None
    meta: Optional[dict] = None
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class ScenarioTemplate(BaseModel):
    id: Optional[int] = None
    inspiration_id: Optional[int] = None
    title: str
    summary: Optional[str] = None
    roles: Optional[dict] = None
    conflict: Optional[str] = None
    meta: Optional[dict] = None
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class InspirationCaptureRequest(BaseModel):
    source_type: Literal["wechat_video", "douyin_video", "public_article", "other"] = "other"
    source_url: Optional[str] = Field(default=None, description="可選，來源 URL")
    raw_text: str = Field(..., description="抽取後的純文本")
    tags: List[str] = Field(default_factory=list)


class InspirationCaptureResult(BaseModel):
    inspiration_id: int
    highlights: List[HighlightNode]
    templates: List[ScenarioTemplate]
