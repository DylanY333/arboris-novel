from __future__ import annotations

from datetime import datetime
from typing import List, Literal, Optional

from pydantic import BaseModel, Field


class BatchJobCreate(BaseModel):
    job_type: Literal["novel", "material", "novel_analysis", "shadow_test"]
    target_options: Optional[dict] = Field(default=None, description="任務預設選項")


class BatchJobRead(BaseModel):
    id: int
    job_type: str
    status: str
    total_items: int
    processed_items: int
    success_count: int
    fail_count: int
    target_options: Optional[dict]
    created_at: datetime
    updated_at: datetime
    started_at: Optional[datetime] = None
    finished_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class BatchJobItemRead(BaseModel):
    id: int
    sequence_no: int
    filename: str
    status: str
    result_reference: Optional[str]
    error_message: Optional[str]
    created_at: datetime
    updated_at: datetime
    started_at: Optional[datetime] = None
    finished_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class BatchJobDetail(BatchJobRead):
    items: List[BatchJobItemRead] = Field(default_factory=list)
