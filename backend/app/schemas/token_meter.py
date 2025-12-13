from __future__ import annotations

from datetime import datetime
from typing import Any, List, Optional

from pydantic import BaseModel, Field


class TokenEstimateRequest(BaseModel):
    project_id: Optional[str] = Field(default=None)
    chapter_id: Optional[int] = Field(default=None)
    provider: Optional[str] = Field(default=None)
    model: str = Field(default="gpt-4o-mini")
    prompt_chars: int = Field(default=0, ge=0)
    context_chars: List[int] = Field(default_factory=list)
    persona_overhead_tokens: int = Field(default=0, ge=0)
    expected_output_words: int = Field(default=800, ge=0)
    actual_prompt_tokens: Optional[int] = Field(default=None)
    actual_completion_tokens: Optional[int] = Field(default=None)


class TokenBudgetSnapshot(BaseModel):
    project_spent: float = 0.0
    project_budget: Optional[float] = None
    project_ratio: Optional[float] = None
    monthly_spent: float = 0.0
    monthly_budget: Optional[float] = None
    monthly_ratio: Optional[float] = None


class TokenSavingsStats(BaseModel):
    samples: int
    json_chars: int
    toon_chars: int
    delta_chars: int
    delta_percent: float


class TokenEstimateResponse(BaseModel):
    enabled: bool = True
    provider: str
    model: str
    prompt_tokens: int
    context_tokens: int
    completion_tokens: int
    total_tokens: int
    cost: float
    currency: str
    warnings: List[str] = Field(default_factory=list)
    downgrade_hint: Optional[str] = None
    context_limit: int
    budget: Optional[TokenBudgetSnapshot] = None


class TokenUsageCreate(BaseModel):
    project_id: str
    chapter_id: Optional[int] = None
    provider: str
    model: str
    prompt_tokens: int
    completion_tokens: int
    context_tokens: int = 0
    cost_override: Optional[float] = None
    metadata: Optional[dict[str, Any]] = None


class TokenUsageRead(BaseModel):
    id: int
    project_id: str
    chapter_id: Optional[int]
    provider: str
    model: str
    prompt_tokens: int
    completion_tokens: int
    total_tokens: int
    cost: float
    currency: str
    metadata: Optional[dict[str, Any]]
    occurred_at: datetime
    created_at: datetime

    class Config:
        from_attributes = True


class TokenUsageListResponse(BaseModel):
    items: List[TokenUsageRead]
    total: int


class TokenUsageSummary(BaseModel):
    total_cost: float
    total_tokens: float
    records: int
    monthly_cost: float
    monthly_tokens: float
    budget: Optional[TokenBudgetSnapshot] = None
    context_savings: Optional[TokenSavingsStats] = None
    stage_breakdown: Optional[dict] = None
