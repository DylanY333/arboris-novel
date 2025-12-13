from __future__ import annotations

import asyncio
from typing import Optional

from sqlalchemy.ext.asyncio import AsyncSession

from ..repositories.chunk_cache_repository import ChunkCacheRepository


class ChunkCacheService:
    """封装 chunk 拆解結果的快取操作。"""

    def __init__(self, session: AsyncSession):
        self.session = session
        self.repo = ChunkCacheRepository(session)
        self._lock = asyncio.Lock()

    async def get(self, *, chunk_hash: str, dimension: str) -> Optional[dict]:
        cached = await self.repo.get_cached(chunk_hash, dimension)
        if not cached:
            return None
        return cached.result

    async def set(self, *, chunk_hash: str, dimension: str, result: dict) -> None:
        async with self._lock:
            cached = await self.repo.get_cached(chunk_hash, dimension)
            if cached:
                await self.repo.update_fields(cached, result=result)
            else:
                instance = self.repo.model(chunk_hash=chunk_hash, dimension=dimension, result=result)
                self.session.add(instance)
            await self.session.flush()
