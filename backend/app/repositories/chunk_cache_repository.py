from typing import Optional, Sequence

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from .base import BaseRepository
from ..models import ChunkExtractionCache


class ChunkCacheRepository(BaseRepository[ChunkExtractionCache]):
    model = ChunkExtractionCache

    async def get_cached(self, chunk_hash: str, dimension: str) -> Optional[ChunkExtractionCache]:
        stmt = select(ChunkExtractionCache).where(
            ChunkExtractionCache.chunk_hash == chunk_hash,
            ChunkExtractionCache.dimension == dimension,
        )
        result = await self.session.execute(stmt)
        return result.scalars().first()

    async def get_existing_hashes(self, chunk_hashes: Sequence[str], dimension: str) -> set[str]:
        if not chunk_hashes:
            return set()
        stmt = select(ChunkExtractionCache.chunk_hash).where(
            ChunkExtractionCache.dimension == dimension,
            ChunkExtractionCache.chunk_hash.in_(list(chunk_hashes)),
        )
        result = await self.session.execute(stmt)
        return set(result.scalars().all())
