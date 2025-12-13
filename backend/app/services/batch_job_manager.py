from __future__ import annotations

import asyncio
import logging

from sqlalchemy import select

from ..db.session import AsyncSessionLocal
from ..models import BatchJob
from ..repositories.batch_job_repository import BatchJobRepository
from .batch_job_service import BatchJobService


logger = logging.getLogger(__name__)


class BatchJobManager:
    def __init__(self) -> None:
        self._queue: asyncio.Queue[int] = asyncio.Queue()
        self._worker: asyncio.Task | None = None

    async def enqueue(self, job_id: int) -> None:
        await self._queue.put(job_id)
        if not self._worker or self._worker.done():
            self._worker = asyncio.create_task(self._worker_loop())

    async def _worker_loop(self) -> None:
        while True:
            job_id = await self._queue.get()
            try:
                async with AsyncSessionLocal() as session:
                    service = BatchJobService(session)
                    await service.process_job(job_id)
            except Exception:
                logger.exception("批次任務處理失敗 job_id=%s", job_id)
            finally:
                self._queue.task_done()


batch_job_manager = BatchJobManager()


async def resume_incomplete_batch_jobs() -> None:
    async with AsyncSessionLocal() as session:
        repo = BatchJobRepository(session)
        stmt = select(BatchJob.id).where(BatchJob.status.in_(["queued", "processing"]))
        result = await session.execute(stmt)
        for job_id in result.scalars().all():
            await batch_job_manager.enqueue(job_id)
