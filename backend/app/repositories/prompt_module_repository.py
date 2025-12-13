from __future__ import annotations

from typing import Optional
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from .base import BaseRepository
from ..models import PromptModule


class PromptModuleRepository(BaseRepository[PromptModule]):
    model = PromptModule

    def __init__(self, session: AsyncSession):
        super().__init__(session)

    async def get_by_module_id(self, module_id: str) -> Optional[PromptModule]:
        stmt = select(self.model).where(self.model.module_id == module_id)
        result = await self.session.execute(stmt)
        return result.scalars().first()
