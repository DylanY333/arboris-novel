from __future__ import annotations

from typing import Iterable, Optional

from sqlalchemy import Select, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from ..models import BatchJob, BatchJobItem


class BatchJobRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create_job(self, **data) -> BatchJob:
        job = BatchJob(**data)
        self.session.add(job)
        await self.session.flush()
        return job

    async def get_job(self, job_id: int) -> Optional[BatchJob]:
        return await self.session.get(BatchJob, job_id)

    async def list_jobs(self, user_id: int) -> list[BatchJob]:
        stmt = (
            select(BatchJob)
            .where(BatchJob.user_id == user_id)
            .order_by(BatchJob.created_at.desc())
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def create_item(self, **data) -> BatchJobItem:
        item = BatchJobItem(**data)
        self.session.add(item)
        await self.session.flush()
        return item

    async def next_sequence(self, job_id: int) -> int:
        stmt = select(func.coalesce(func.max(BatchJobItem.sequence_no), 0)).where(BatchJobItem.job_id == job_id)
        result = await self.session.execute(stmt)
        return result.scalar_one() + 1

    async def list_pending_items(self, job_id: int) -> list[BatchJobItem]:
        stmt = (
            select(BatchJobItem)
            .where(BatchJobItem.job_id == job_id, BatchJobItem.status.in_("queued"))
            .order_by(BatchJobItem.sequence_no.asc())
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def fetch_next_item(self, job_id: int) -> Optional[BatchJobItem]:
        stmt = (
            select(BatchJobItem)
            .where(BatchJobItem.job_id == job_id, BatchJobItem.status == "queued")
            .order_by(BatchJobItem.sequence_no.asc())
            .limit(1)
        )
        result = await self.session.execute(stmt)
        return result.scalars().first()

    async def count_items_by_status(self, job_id: int) -> dict[str, int]:
        stmt = (
            select(BatchJobItem.status, func.count(BatchJobItem.id))
            .where(BatchJobItem.job_id == job_id)
            .group_by(BatchJobItem.status)
        )
        result = await self.session.execute(stmt)
        return {row[0]: row[1] for row in result.all()}
