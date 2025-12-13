from __future__ import annotations

from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, Field


class CITAFItem(BaseModel):
    id: Optional[str] = None
    label: str
    description: Optional[str] = None
    examples: Optional[List[str]] = None
    strength: Optional[int] = None
    tags: Optional[List[str]] = None


class CITAFSummary(BaseModel):
    core_conflict: Optional[str] = None
    fatal_flaw: Optional[str] = None
    growth_arc_hint: Optional[str] = None
    theme_links: Optional[List[str]] = None


class CITAFv2(BaseModel):
    contradictions: List[CITAFItem] = Field(default_factory=list)
    instincts: List[CITAFItem] = Field(default_factory=list)
    triggers: List[CITAFItem] = Field(default_factory=list)
    aspirations: List[CITAFItem] = Field(default_factory=list)
    fears: List[CITAFItem] = Field(default_factory=list)
    summary: Optional[CITAFSummary] = None


class CharacterStorySignals(BaseModel):
    is_protagonist: bool = False
    is_antagonist: bool = False
    is_love_interest: bool = False
    importance_level: Optional[int] = None
    pov_weight: Optional[int] = None
    screen_time_level: Optional[str] = None


class CharacterProfile(BaseModel):
    id: str
    project_id: Optional[str] = None
    novel_id: Optional[str] = None

    name: str
    zh_name: Optional[str] = None
    alias: Optional[str] = None
    gender: Optional[str] = None
    age: Optional[int] = None
    age_label: Optional[str] = None
    role: Optional[str] = None
    archetype: Optional[str] = None

    brief: Optional[str] = None
    biography: Optional[str] = None
    appearance: Optional[str] = None
    occupation: Optional[str] = None
    background: Optional[str] = None
    tags: Optional[List[str]] = None

    citaf: CITAFv2 = Field(default_factory=CITAFv2)
    story_signals: Optional[CharacterStorySignals] = None

    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None


class CharacterProfileCreate(BaseModel):
    project_id: Optional[str] = None
    novel_id: Optional[str] = None

    name: str
    zh_name: Optional[str] = None
    alias: Optional[str] = None
    gender: Optional[str] = None
    age: Optional[int] = None
    age_label: Optional[str] = None
    role: Optional[str] = None
    archetype: Optional[str] = None

    brief: Optional[str] = None
    biography: Optional[str] = None
    appearance: Optional[str] = None
    occupation: Optional[str] = None
    background: Optional[str] = None
    tags: Optional[List[str]] = None

    citaf: CITAFv2 = Field(default_factory=CITAFv2)
    story_signals: Optional[CharacterStorySignals] = None


class CharacterProfileUpdate(BaseModel):
    project_id: Optional[str] = None
    novel_id: Optional[str] = None

    name: Optional[str] = None
    zh_name: Optional[str] = None
    alias: Optional[str] = None
    gender: Optional[str] = None
    age: Optional[int] = None
    age_label: Optional[str] = None
    role: Optional[str] = None
    archetype: Optional[str] = None

    brief: Optional[str] = None
    biography: Optional[str] = None
    appearance: Optional[str] = None
    occupation: Optional[str] = None
    background: Optional[str] = None
    tags: Optional[List[str]] = None

    citaf: Optional[CITAFv2] = None
    story_signals: Optional[CharacterStorySignals] = None
