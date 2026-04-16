from __future__ import annotations

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class ResumeTarget(BaseModel):
    project_id: str
    chapter_id: Optional[int] = None
    route_name: Optional[str] = None
    path: str
    label: str
    source: str


class HomeRecentProject(BaseModel):
    id: str
    title: str
    status: str
    updated_at: Optional[datetime] = None


class HomeRecentSnapshot(BaseModel):
    snapshot_id: str
    created_at: str
    producer_task_id: str
    relative_path: str
    project_id: Optional[str] = None
    chapter_id: Optional[int] = None
    route_hint: Optional[str] = None


class HomeSurfaceFlags(BaseModel):
    dashboard: bool = True
    chat_assistant: bool = True
    novel_workspace: bool = True
    resource_planner: bool = True
    character_center: bool = True
    material_library: bool = True
    token_dashboard: bool = True
    model_council: bool = True
    highlight_library: bool = True
    story_graph_tools: bool = True


class HomeSummaryResponse(BaseModel):
    resume_target: Optional[ResumeTarget] = None
    recent_projects: list[HomeRecentProject] = Field(default_factory=list)
    recent_snapshots: list[HomeRecentSnapshot] = Field(default_factory=list)
    update_logs: list[dict] = Field(default_factory=list)
    surface_flags: HomeSurfaceFlags = Field(default_factory=HomeSurfaceFlags)


class DashboardImportItem(BaseModel):
    id: int
    filename: str
    extraction_status: str
    created_at: Optional[datetime] = None
    progress_percent: int = 0


class DashboardBatchJobItem(BaseModel):
    id: int
    job_type: str
    status: str
    created_at: Optional[datetime] = None
    total_items: int = 0
    processed_items: int = 0


class DashboardSummaryResponse(BaseModel):
    llm_config_ready: bool = False
    latest_imports: list[DashboardImportItem] = Field(default_factory=list)
    active_batch_jobs: list[DashboardBatchJobItem] = Field(default_factory=list)
    rag_debug_v3_available: bool = True
    story_engine_available: bool = True
    writing_desk_available: bool = True
    settings_available: bool = True
    import_tools_available: bool = True
