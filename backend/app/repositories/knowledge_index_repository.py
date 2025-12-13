from __future__ import annotations

from typing import Iterable, Optional
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from .base import BaseRepository
from ..models import KnowledgeIndexEntry


class KnowledgeIndexRepository(BaseRepository[KnowledgeIndexEntry]):
    model = KnowledgeIndexEntry

    def __init__(self, session: AsyncSession):
        super().__init__(session)

    async def list_by_category(self, category: Optional[str]) -> Iterable[KnowledgeIndexEntry]:
        stmt = select(self.model)
        if category:
            stmt = stmt.where(self.model.category == category)
        result = await self.session.execute(stmt)
        return result.scalars().all()
