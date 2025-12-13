from __future__ import annotations

from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession

from ..models import PromptModule
from ..repositories.prompt_module_repository import PromptModuleRepository
from ..schemas.prompt_module import PromptModuleCreate, PromptModuleUpdate


class PromptEngineService:
    """管理與查詢提示詞模組的核心服務。"""

    def __init__(self, session: AsyncSession):
        self.repo = PromptModuleRepository(session)
        self.session = session

    async def create(self, payload: PromptModuleCreate) -> PromptModule:
        instance = PromptModule(**payload.model_dump())
        return await self.repo.add(instance)

    async def update(self, module_id: str, payload: PromptModuleUpdate) -> Optional[PromptModule]:
        existing = await self.repo.get_by_module_id(module_id)
        if not existing:
            return None
        await self.repo.update_fields(existing, **{k: v for k, v in payload.model_dump(exclude_unset=True).items()})
        return existing

    async def get(self, module_id: str) -> Optional[PromptModule]:
        return await self.repo.get_by_module_id(module_id)

    async def list(self, category: Optional[str] = None):
        filters = {"category": category} if category else None
        return await self.repo.list(filters=filters)
