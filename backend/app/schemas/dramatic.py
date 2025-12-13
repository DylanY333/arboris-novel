from __future__ import annotations

from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, Field, ConfigDict


class RelationEdgeCreate(BaseModel):
    project_id: str
    chapter_id: Optional[int] = None
    source_name: str
    target_name: str
    relation_type: str
    intensity: int = Field(default=0, ge=-10, le=10)
    sentiment: Optional[str] = None
    summary: Optional[str] = None
    metadata: Optional[dict] = Field(default=None, alias="metadata_json")


class RelationEdgeRead(RelationEdgeCreate):
    id: int
    created_at: datetime
    updated_at: datetime
    model_config = ConfigDict(from_attributes=True, populate_by_name=True)


class PlotNodeCreate(BaseModel):
    project_id: str
    chapter_id: Optional[int] = None
    title: str
    summary: Optional[str] = None
    node_type: Optional[str] = None
    sequence_label: Optional[str] = None
    storyline: Optional[str] = None
    time_marker: Optional[str] = None
    metadata: Optional[dict] = Field(default=None, alias="metadata_json")


class PlotNodeRead(PlotNodeCreate):
    id: int
    created_at: datetime
    model_config = ConfigDict(from_attributes=True, populate_by_name=True)


class PlotEdgeCreate(BaseModel):
    project_id: str
    src_id: int
    dst_id: int
    rel: str = "causes"
    weight: float = 1.0
    note: Optional[str] = None
    metadata: Optional[dict] = Field(default=None, alias="metadata_json")


class PlotEdgeRead(PlotEdgeCreate):
    id: int
    created_at: datetime
    model_config = ConfigDict(from_attributes=True, populate_by_name=True)


class StorylineMapCreate(BaseModel):
    project_id: str
    chapter_id: Optional[int] = None
    storyline: str
    summary: Optional[str] = None
    metadata: Optional[dict] = Field(default=None, alias="metadata_json")


class StorylineMapRead(StorylineMapCreate):
    id: int
    created_at: datetime
    model_config = ConfigDict(from_attributes=True, populate_by_name=True)


class DramaticGraphResponse(BaseModel):
    relations: List[RelationEdgeRead] = []


class PlotGraphResponse(BaseModel):
    nodes: List[PlotNodeRead] = []
    edges: List[PlotEdgeRead] = []
    storylines: List[StorylineMapRead] = []

class StorylineListResponse(BaseModel):
    storylines: List[StorylineMapRead] = []


class RelationImportRequest(BaseModel):
    relations: List[RelationEdgeCreate]


class PlotImportRequest(BaseModel):
    nodes: List[PlotNodeCreate] = []
    edges: List[PlotEdgeCreate] = []
    storylines: List[StorylineMapCreate] = []
