from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..models import BatchJob, Chapter, LLMConfig, NovelImport, NovelProject, UpdateLog
from ..schemas.admin import UpdateLogRead
from ..schemas.surface_summary import (
    DashboardBatchJobItem,
    DashboardImportItem,
    DashboardSummaryResponse,
    HomeRecentProject,
    HomeRecentSnapshot,
    HomeSummaryResponse,
    ResumeTarget,
)
from .prompt_engine.snapshot_index_writer_v1 import INDEX_RELATIVE_PATH


class SurfaceSummaryService:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_home_summary(self, user_id: int) -> HomeSummaryResponse:
        recent_projects = await self._load_recent_projects(user_id)
        project_ids = {project.id for project in recent_projects}
        recent_snapshots = await self._load_recent_snapshots(project_ids)
        update_logs = await self._load_update_logs()
        resume_target = await self._build_resume_target(recent_snapshots, recent_projects)
        return HomeSummaryResponse(
            resume_target=resume_target,
            recent_projects=recent_projects,
            recent_snapshots=recent_snapshots,
            update_logs=update_logs,
        )

    async def get_dashboard_summary(self, user_id: int) -> DashboardSummaryResponse:
        llm_config_ready = await self._has_ready_llm_config(user_id)
        latest_imports = await self._load_latest_imports(user_id)
        active_batch_jobs = await self._load_active_batch_jobs(user_id)
        return DashboardSummaryResponse(
            llm_config_ready=llm_config_ready,
            latest_imports=latest_imports,
            active_batch_jobs=active_batch_jobs,
        )

    async def _load_recent_projects(self, user_id: int, *, limit: int = 5) -> list[HomeRecentProject]:
        result = await self.session.execute(
            select(NovelProject)
            .where(NovelProject.user_id == user_id)
            .order_by(NovelProject.updated_at.desc())
            .limit(limit)
        )
        projects = result.scalars().all()
        return [
            HomeRecentProject(
                id=project.id,
                title=project.title,
                status=project.status,
                updated_at=project.updated_at,
            )
            for project in projects
        ]

    async def _load_update_logs(self, *, limit: int = 5) -> list[dict]:
        result = await self.session.execute(
            select(UpdateLog)
            .order_by(UpdateLog.is_pinned.desc(), UpdateLog.created_at.desc())
            .limit(limit)
        )
        logs = result.scalars().all()
        return [UpdateLogRead.model_validate(log).model_dump(mode="json") for log in logs]

    async def _has_ready_llm_config(self, user_id: int) -> bool:
        result = await self.session.execute(select(LLMConfig).where(LLMConfig.user_id == user_id).limit(1))
        config = result.scalars().first()
        if not config:
            return False
        return bool(config.llm_provider_model and config.llm_provider_url and config.llm_provider_api_key)

    async def _load_latest_imports(self, user_id: int, *, limit: int = 5) -> list[DashboardImportItem]:
        result = await self.session.execute(
            select(NovelImport)
            .where(NovelImport.user_id == user_id)
            .order_by(NovelImport.created_at.desc())
            .limit(limit)
        )
        rows = result.scalars().all()
        return [
            DashboardImportItem(
                id=item.id,
                filename=item.filename,
                extraction_status=item.extraction_status,
                created_at=item.created_at,
                progress_percent=item.progress_percent,
            )
            for item in rows
        ]

    async def _load_active_batch_jobs(self, user_id: int, *, limit: int = 5) -> list[DashboardBatchJobItem]:
        result = await self.session.execute(
            select(BatchJob)
            .where(BatchJob.user_id == user_id, BatchJob.status.in_(["queued", "processing", "running"]))
            .order_by(BatchJob.created_at.desc())
            .limit(limit)
        )
        rows = result.scalars().all()
        return [
            DashboardBatchJobItem(
                id=item.id,
                job_type=item.job_type,
                status=item.status,
                created_at=item.created_at,
                total_items=item.total_items,
                processed_items=item.processed_items,
            )
            for item in rows
        ]

    async def _load_recent_snapshots(self, user_project_ids: set[str], *, limit: int = 5) -> list[HomeRecentSnapshot]:
        payload = self._load_snapshot_index()
        snapshots = payload.get("snapshots", []) if isinstance(payload, dict) else []
        if not isinstance(snapshots, list):
            return []

        items: list[HomeRecentSnapshot] = []
        for entry in snapshots:
            if not isinstance(entry, dict):
                continue
            project_id, chapter_id = await self._resolve_snapshot_project(entry)
            if project_id is None:
                continue
            if user_project_ids and project_id not in user_project_ids:
                continue
            items.append(
                HomeRecentSnapshot(
                    snapshot_id=str(entry.get("snapshot_id") or ""),
                    created_at=str(entry.get("created_at") or ""),
                    producer_task_id=str(entry.get("producer_task_id") or ""),
                    relative_path=str(entry.get("relative_path") or ""),
                    project_id=project_id,
                    chapter_id=chapter_id,
                    route_hint=self._clean_str(entry.get("route_hint")) or "/writing-desk",
                )
            )
            if len(items) >= limit:
                break
        return items

    async def _build_resume_target(
        self,
        recent_snapshots: list[HomeRecentSnapshot],
        recent_projects: list[HomeRecentProject],
    ) -> Optional[ResumeTarget]:
        if not recent_snapshots:
            return None
        project_lookup = {project.id: project for project in recent_projects}
        entry = recent_snapshots[0]
        project = project_lookup.get(entry.project_id or "")
        title = project.title if project else "最近工作"
        label = f"继续《{title}》" if title else "继续写作"
        return ResumeTarget(
            project_id=entry.project_id or "",
            chapter_id=entry.chapter_id,
            route_name="WritingDesk",
            path=entry.route_hint or "/writing-desk",
            label=label,
            source="snapshot_index",
        )

    async def _resolve_snapshot_project(self, entry: dict[str, Any]) -> tuple[Optional[str], Optional[int]]:
        project_id = self._clean_str(entry.get("project_id"))
        chapter_id = self._clean_int(entry.get("chapter_id"))
        if project_id is None and chapter_id is not None:
            result = await self.session.execute(select(Chapter.project_id).where(Chapter.id == chapter_id))
            project_id = result.scalar_one_or_none()
        return project_id, chapter_id

    def _load_snapshot_index(self) -> dict[str, Any]:
        index_path = Path(".").resolve() / INDEX_RELATIVE_PATH
        if not index_path.exists():
            return {"version": "v1", "snapshots": []}
        try:
            payload = json.loads(index_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            return {"version": "v1", "snapshots": []}
        if not isinstance(payload, dict):
            return {"version": "v1", "snapshots": []}
        if not isinstance(payload.get("snapshots"), list):
            payload["snapshots"] = []
        return payload

    @staticmethod
    def _clean_str(value: Any) -> Optional[str]:
        if isinstance(value, str):
            stripped = value.strip()
            return stripped or None
        return None

    @staticmethod
    def _clean_int(value: Any) -> Optional[int]:
        if isinstance(value, bool):
            return None
        if isinstance(value, int):
            return value
        if isinstance(value, float) and value.is_integer():
            return int(value)
        if isinstance(value, str):
            stripped = value.strip()
            if stripped.isdigit() or (stripped.startswith("-") and stripped[1:].isdigit()):
                try:
                    return int(stripped)
                except ValueError:
                    return None
        return None
