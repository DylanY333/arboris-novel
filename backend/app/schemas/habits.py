from __future__ import annotations

from datetime import date, datetime
from typing import Optional

from pydantic import BaseModel, Field


class HabitStats(BaseModel):
    metric_date: date
    stats: dict


class MonthlyReport(BaseModel):
    user_id: int
    month: str = Field(..., description="YYYY-MM")
    summary: dict = Field(default_factory=dict, alias="summary_json")
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True
        populate_by_name = True
