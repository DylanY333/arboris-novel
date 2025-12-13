from __future__ import annotations

from datetime import datetime
from typing import Any, Dict, List, Optional
from uuid import uuid4

from pydantic import BaseModel, Field

from .character_patch import CITAFSignals


class CharacterProfile(BaseModel):
    """In-memory representation of a character profile."""

    id: str = Field(default_factory=lambda: str(uuid4()))
    identity_core: Dict[str, Any] = Field(default_factory=dict)
    psychology: Dict[str, Any] = Field(default_factory=dict)
    voice: Dict[str, Any] = Field(default_factory=dict)
    citaf: Optional[CITAFSignals] = None
    tags: List[str] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)


class CharacterProfileList(BaseModel):
    """List container for character profiles."""

    items: List[CharacterProfile]
    total: int


class CharacterContext(BaseModel):
    """輸出角色的寫作上下文摘要。"""

    character_id: str
    context_text: str
    sections: Optional[Dict[str, str]] = None
