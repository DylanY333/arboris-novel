from typing import List, Optional

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from .base import BaseRepository
from ..models import PromptVersion


class PromptVersionRepository(BaseRepository[PromptVersion]):
    model = PromptVersion

    async def list_versions(self, prompt_id: int) -> List[PromptVersion]:
        stmt = select(PromptVersion).where(PromptVersion.prompt_id == prompt_id).order_by(PromptVersion.version.desc())
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def get_version(self, prompt_id: int, version: int) -> Optional[PromptVersion]:
        stmt = select(PromptVersion).where(
            PromptVersion.prompt_id == prompt_id,
            PromptVersion.version == version,
        )
        result = await self.session.execute(stmt)
        return result.scalars().first()

    async def get_next_version(self, prompt_id: int) -> int:
        stmt = select(func.max(PromptVersion.version)).where(PromptVersion.prompt_id == prompt_id)
        result = await self.session.execute(stmt)
        current = result.scalar()
        return (current or 0) + 1
