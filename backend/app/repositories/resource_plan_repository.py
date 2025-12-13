from __future__ import annotations

from typing import Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..models import ResourcePlan


class ResourcePlanRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_by_scope(self, project_id: str, chapter_id: Optional[int]) -> Optional[ResourcePlan]:
        stmt = select(ResourcePlan).where(ResourcePlan.project_id == project_id)
        if chapter_id is None:
            stmt = stmt.where(ResourcePlan.chapter_id.is_(None))
        else:
            stmt = stmt.where(ResourcePlan.chapter_id == chapter_id)
        result = await self.session.execute(stmt)
        return result.scalars().first()

    async def upsert(
        self,
        *,
        project_id: str,
        chapter_id: Optional[int],
        source: str,
        cast_json: Optional[dict],
        locations_json: Optional[dict],
        props_json: Optional[dict],
        rules_json: Optional[dict],
        quotes_json: Optional[dict],
        evidence_json: Optional[dict],
        notes: Optional[str] = None,
    ) -> ResourcePlan:
        plan = await self.get_by_scope(project_id, chapter_id)
        payload = {
            "source": source,
            "cast_json": cast_json,
            "locations_json": locations_json,
            "props_json": props_json,
            "rules_json": rules_json,
            "quotes_json": quotes_json,
            "evidence_json": evidence_json,
            "notes": notes,
        }
        if plan:
            for key, value in payload.items():
                setattr(plan, key, value)
        else:
            plan = ResourcePlan(project_id=project_id, chapter_id=chapter_id, **payload)
            self.session.add(plan)
        await self.session.flush()
        return plan

    async def list_by_project(self, project_id: str, *, limit: int = 20, offset: int = 0) -> list[ResourcePlan]:
        stmt = (
            select(ResourcePlan)
            .where(ResourcePlan.project_id == project_id)
            .order_by(ResourcePlan.updated_at.desc())
            .offset(offset)
        )
        if limit:
            stmt = stmt.limit(limit)
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def delete(self, plan: ResourcePlan) -> None:
        await self.session.delete(plan)
