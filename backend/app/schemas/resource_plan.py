from __future__ import annotations

from datetime import datetime
from typing import Any, List, Optional

from pydantic import BaseModel, Field


class ResourcePlanItem(BaseModel):
    resource_id: Optional[int] = Field(default=None, description="對應的全局資源 ID，若為臨時內容則為空")
    title: str = Field(description="資源標題，例如角色名或場景名")
    subtitle: Optional[str] = None
    summary: Optional[str] = None
    evidence: Optional[str] = Field(
        default=None,
        description="10-30 字證據摘錄，幫助 Writer 快速對齊出處",
    )
    tags: List[str] = Field(default_factory=list)
    metadata: dict[str, Any] = Field(default_factory=dict)


class ResourcePlanGenerateRequest(BaseModel):
    project_id: str
    chapter_id: Optional[int] = None
    chapter_number: Optional[int] = None
    chapter_title: Optional[str] = None
    outline_hint: Optional[str] = None
    focus_characters: Optional[List[int]] = None
    include_material_ids: Optional[List[int]] = None
    force_refresh: bool = False


class ResourcePlanRead(BaseModel):
    id: int
    project_id: str
    chapter_id: Optional[int]
    source: str
    cast: List[ResourcePlanItem] = Field(default_factory=list)
    locations: List[ResourcePlanItem] = Field(default_factory=list)
    props: List[ResourcePlanItem] = Field(default_factory=list)
    rules: List[ResourcePlanItem] = Field(default_factory=list)
    quotes: List[ResourcePlanItem] = Field(default_factory=list)
    missing_categories: List[str] = Field(default_factory=list)
    resource_request: Optional[str] = None
    notes: Optional[str] = None
    toon_packet: Optional[str] = Field(default=None, description="TOON 格式的整體資料包")
    token_stats: Optional["ResourcePlanTokenStats"] = Field(
        default=None,
        description="JSON 與 TOON 的概略字元/節省信息",
    )
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class ResourcePlanTokenStats(BaseModel):
    json_chars: int
    toon_chars: int
    delta_chars: int
    delta_percent: float
