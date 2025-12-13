from __future__ import annotations

from datetime import datetime
from typing import Literal, Optional

from pydantic import BaseModel, Field


class VoiceIntentRequest(BaseModel):
    transcript: str = Field(..., description="語音轉文字結果")
    project_id: Optional[str] = Field(default=None, description="關聯專案")
    chapter_id: Optional[int] = Field(default=None, description="關聯章節")
    cursor_hint: Optional[dict] = Field(default=None, description="前端提供的游標/段落上下文")


class VoiceIntent(BaseModel):
    intent_type: Literal["rewrite_span", "insert_text", "ask_advice", "move_cursor", "unknown"]
    target: Optional[dict] = None
    suggestion: Optional[str] = None
    extra: Optional[dict] = None


class VoiceCommandRecord(BaseModel):
    id: int
    transcript: str
    intent: Optional[dict]
    created_at: datetime

    class Config:
        from_attributes = True
