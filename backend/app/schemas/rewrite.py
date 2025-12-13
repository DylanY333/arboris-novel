from __future__ import annotations

from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, Field


class RewriteSuggestion(BaseModel):
    id: str
    text: str
    style: Optional[str] = None
    reason: Optional[str] = None


class RewriteRequest(BaseModel):
    project_id: Optional[str] = Field(default=None, description="可選，若為專案內改寫")
    chapter_id: Optional[int] = Field(default=None, description="章節 ID")
    paragraph_index: Optional[int] = None
    sentence_index: Optional[int] = None
    char_range: Optional[List[int]] = Field(default=None, description="[start, end] 字元範圍")
    source_text: str = Field(..., description="欲改寫的原文片段")
    style_hint: Optional[str] = Field(default=None, description="風格提示，如 爽文/虐文/搞笑")
    n_suggestions: int = Field(default=3, ge=1, le=5, description="候選數量")


class RewriteSuggestionResponse(BaseModel):
    history_id: int
    suggestions: List[RewriteSuggestion]


class RewriteApplyRequest(BaseModel):
    history_id: int
    suggestion_id: str


class RewriteHistoryRead(BaseModel):
    id: int
    project_id: Optional[str] = None
    chapter_id: Optional[int] = None
    chosen_suggestion_id: Optional[str] = None
    style_hint: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True
