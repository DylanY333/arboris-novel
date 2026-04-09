from __future__ import annotations

from datetime import datetime
from typing import Any, Dict, List, Literal, Optional

from pydantic import BaseModel, ConfigDict, Field

AssistantIntent = Literal[
    "research",
    "outline",
    "draft",
    "rewrite",
    "hook_repair",
    "prompt_review",
]
SafetyMode = Literal["snapshot_only", "execute_guarded"]
HookStatus = Literal["open", "resolved", "overdue"]
FeedbackSource = Literal["human", "assistant", "auto_eval"]


class OpenClawAssistantRequest(BaseModel):
    project_id: str
    novel_id: Optional[str] = None
    chapter_id: Optional[str] = None
    scene_id: Optional[str] = None
    intent: AssistantIntent
    payload_v3_ref: Dict[str, Any] = Field(default_factory=dict)
    constraints: Dict[str, Any] = Field(default_factory=dict)
    safety_mode: SafetyMode = "snapshot_only"

    model_config = ConfigDict(extra="forbid")


class OpenClawToolCall(BaseModel):
    tool: str
    mode: str
    reason: str
    args: Dict[str, Any] = Field(default_factory=dict)

    model_config = ConfigDict(extra="forbid")


class OpenClawMemoryRead(BaseModel):
    scope: str
    ref: str
    reason: str

    model_config = ConfigDict(extra="forbid")


class MutationPlanRef(BaseModel):
    plan_id: str
    mode: str
    writeback: str
    requires_reviewer_verdict: bool

    model_config = ConfigDict(extra="forbid")


class Rollbackability(BaseModel):
    status: str
    rollback_required: bool
    snapshot_ref: Optional[str] = None

    model_config = ConfigDict(extra="forbid")


class HookAction(BaseModel):
    action: str
    hook_id: Optional[str] = None
    detail: Dict[str, Any] = Field(default_factory=dict)

    model_config = ConfigDict(extra="forbid")


class OpenClawAssistantResponse(BaseModel):
    intent: AssistantIntent
    intent_label_zh: str
    assistant_plan: List[str] = Field(default_factory=list)
    prompt_blocks: List[Dict[str, Any]] = Field(default_factory=list)
    tool_calls: List[OpenClawToolCall] = Field(default_factory=list)
    memory_reads: List[OpenClawMemoryRead] = Field(default_factory=list)
    risk_flags: List[str] = Field(default_factory=list)
    hook_actions: List[HookAction] = Field(default_factory=list)
    mutation_plan_ref: MutationPlanRef
    rollbackability: Rollbackability
    evidence_ref: Dict[str, Any] = Field(default_factory=dict)
    safety_mode: SafetyMode

    model_config = ConfigDict(extra="forbid")


class HookChainRecord(BaseModel):
    hook_id: str
    introduced_chapter: str
    intensity_score: float = Field(ge=0.0, le=1.0)
    expected_resolve_chapter: str
    status: HookStatus = "open"
    resolve_chapter: Optional[str] = None
    payoff_type: str
    reader_retention_target: float = Field(ge=0.0, le=1.0)
    linked_scene_ids: List[str] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    model_config = ConfigDict(extra="forbid")


class HookChainCreateRequest(BaseModel):
    introduced_chapter: str
    intensity_score: float = Field(ge=0.0, le=1.0)
    expected_resolve_chapter: str
    payoff_type: str
    reader_retention_target: float = Field(ge=0.0, le=1.0)
    linked_scene_ids: List[str] = Field(default_factory=list)

    model_config = ConfigDict(extra="forbid")


class HookResolveRequest(BaseModel):
    resolve_chapter: str
    payoff_type: Optional[str] = None

    model_config = ConfigDict(extra="forbid")


class EvolutionFeedbackEvent(BaseModel):
    chapter_id: str
    reader_retention_score: float = Field(ge=0.0, le=1.0)
    emotion_density_score: float = Field(ge=0.0, le=1.0)
    hook_closure_rate: float = Field(ge=0.0, le=1.0)
    revision_outcome: str
    source: FeedbackSource = "assistant"
    created_at: datetime = Field(default_factory=datetime.utcnow)

    model_config = ConfigDict(extra="forbid")


class HookStatsResponse(BaseModel):
    total: int
    open: int
    resolved: int
    overdue: int
    closure_rate: float


class EvolutionFeedbackResponse(BaseModel):
    accepted: bool
    event_count: int
    latest: EvolutionFeedbackEvent
