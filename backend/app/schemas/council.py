from __future__ import annotations

from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, Field

from .token_meter import TokenEstimateRequest, TokenEstimateResponse


class CouncilAskRequest(BaseModel):
    project_id: str
    chapter_id: Optional[int] = None
    topic: str = Field(description="審議議題或章節標題")
    prompt_chars: int = 0
    context_chars: List[int] = Field(default_factory=list)
    expected_output_words: int = 0
    persona_overhead_tokens: int = 0
    provider: Optional[str] = None
    model: Optional[str] = None

    def to_token_request(self) -> TokenEstimateRequest:
        payload = {
            "project_id": self.project_id,
            "chapter_id": self.chapter_id,
            "provider": self.provider,
            "model": self.model,
            "prompt_chars": self.prompt_chars,
            "context_chars": self.context_chars,
            "persona_overhead_tokens": self.persona_overhead_tokens,
            "expected_output_words": max(self.expected_output_words, 1),
        }
        filtered = {key: value for key, value in payload.items() if value is not None}
        return TokenEstimateRequest(**filtered)


class CouncilAskResponse(BaseModel):
    enabled: bool
    estimate: Optional[TokenEstimateResponse] = None
    warnings: List[str] = Field(default_factory=list)


class CouncilRunRequest(BaseModel):
    project_id: str
    chapter_id: Optional[int] = None
    topic: str
    session_mode: str = Field(default="single", description="single / sequential / shadow")
    briefing: Optional[dict] = None
    amendments: Optional[dict] = None
    critiques: Optional[dict] = None
    votes: Optional[dict] = None
    shadow_test: Optional[dict] = None
    decision: Optional[str] = None
    patch: Optional[dict] = None
    prompt_chars: Optional[int] = None
    completion_words: Optional[int] = None
    context_chars: Optional[List[int]] = None
    persona_overhead_tokens: Optional[int] = None
    provider: Optional[str] = None
    model: Optional[str] = None


class CouncilLogRead(BaseModel):
    id: int
    project_id: str
    chapter_id: Optional[int]
    topic: str
    session_mode: str
    briefing_json: Optional[dict] = Field(default=None, alias="briefing")
    amendments_json: Optional[dict] = Field(default=None, alias="amendments")
    critiques_json: Optional[dict] = Field(default=None, alias="critiques")
    votes_json: Optional[dict] = Field(default=None, alias="votes")
    shadow_test_json: Optional[dict] = Field(default=None, alias="shadow_test")
    decision: Optional[str] = None
    patch_json: Optional[dict] = Field(default=None, alias="patch")
    token_prompt: int
    token_completion: int
    cost: float
    created_at: datetime

    class Config:
        from_attributes = True


class CouncilLogListResponse(BaseModel):
    items: List[CouncilLogRead]
    total: int
