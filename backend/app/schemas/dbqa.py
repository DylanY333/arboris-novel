from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field


DBQAHealthStatus = Literal["OK", "WARN", "FAIL", "N/A"]


class DBQAHealthEntryRead(BaseModel):
    provider: str
    connectivity_status: DBQAHealthStatus
    schema_status: DBQAHealthStatus
    migration_status: DBQAHealthStatus
    config_status: DBQAHealthStatus
    overall_health: DBQAHealthStatus
    details: dict[str, Any] = Field(default_factory=dict)


class DBQAHealthMatrixRead(BaseModel):
    active_provider: str
    enabled_providers: list[str]
    providers: list[DBQAHealthEntryRead]
