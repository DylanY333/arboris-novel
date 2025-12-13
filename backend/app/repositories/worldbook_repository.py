from __future__ import annotations

from typing import Iterable, Optional
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from .base import BaseRepository
from ..models import WorldbookEntity


class WorldbookRepository(BaseRepository[WorldbookEntity]):
    model = WorldbookEntity

    def __init__(self, session: AsyncSession):
        super().__init__(session)

    async def list_by_project(self, project_id: Optional[str]) -> Iterable[WorldbookEntity]:
        stmt = select(self.model)
        if project_id:
            stmt = stmt.where(self.model.project_id == project_id)
        result = await self.session.execute(stmt)
        return result.scalars().all()

    async def create_entity(self, payload: dict) -> WorldbookEntity:
        instance = WorldbookEntity(**payload)
        return await self.add(instance)

    async def update_entity(self, entity: WorldbookEntity, payload: dict) -> WorldbookEntity:
        await self.update_fields(entity, **payload)
        return entity

    async def delete_entity(self, entity: WorldbookEntity) -> None:
        await self.delete(entity)
