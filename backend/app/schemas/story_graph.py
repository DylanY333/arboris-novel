from __future__ import annotations

from datetime import datetime
from typing import Any, Optional

from pydantic import BaseModel, Field


class StoryGraphNodeBase(BaseModel):
    project_id: str = Field(..., description="節點所屬專案 ID")
    node_type: str = Field(..., max_length=32, description="節點類型，例如 character/event/location")
    name: str = Field(..., max_length=255, description="節點名稱")
    summary: Optional[str] = Field(default=None, description="節點簡述")
    resource_type: Optional[str] = Field(default=None, max_length=32)
    resource_id: Optional[int] = None
    data: Optional[dict[str, Any]] = None


class StoryGraphNodeCreate(StoryGraphNodeBase):
    pass


class StoryGraphNodeUpdate(BaseModel):
    name: Optional[str] = Field(default=None, max_length=255)
    summary: Optional[str] = None
    node_type: Optional[str] = Field(default=None, max_length=32)
    resource_type: Optional[str] = Field(default=None, max_length=32)
    resource_id: Optional[int] = None
    data: Optional[dict[str, Any]] = None


class StoryGraphNodeRead(StoryGraphNodeBase):
    id: int
    user_id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class StoryGraphEdgeBase(BaseModel):
    project_id: str
    source_node_id: int
    target_node_id: int
    relation_type: str = Field(..., max_length=64)
    weight: float = 1.0
    description: Optional[str] = None
    data: Optional[dict[str, Any]] = None


class StoryGraphEdgeCreate(StoryGraphEdgeBase):
    pass


class StoryGraphEdgeRead(StoryGraphEdgeBase):
    id: int
    user_id: int
    created_at: datetime

    class Config:
        from_attributes = True


class CharacterStateSnapshotBase(BaseModel):
    project_id: str
    node_id: int
    chapter_id: Optional[int] = None
    time_marker: Optional[str] = Field(default=None, max_length=255)
    summary: Optional[str] = None
    state: Optional[dict[str, Any]] = None


class CharacterStateSnapshotCreate(CharacterStateSnapshotBase):
    pass


class CharacterStateSnapshotRead(CharacterStateSnapshotBase):
    id: int
    user_id: int
    created_at: datetime

    class Config:
        from_attributes = True
