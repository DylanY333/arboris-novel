from __future__ import annotations

import asyncio
import logging
from typing import Any, Dict, Optional

from ..core.config import settings
from ..schemas.resource_library import ExtractionOptions

logger = logging.getLogger(__name__)


class ExtractionTaskManager:
    """簡易的拆解任務管理器，負責併發控制與失敗重試。"""

    def __init__(self) -> None:
        self._semaphore = asyncio.Semaphore(settings.extraction_max_concurrency)
        self._tasks: dict[int, asyncio.Task[None]] = {}
        self._lock = asyncio.Lock()

    async def cancel(self, import_id: int) -> bool:
        async with self._lock:
            task = self._tasks.get(import_id)
            if task and not task.done():
                task.cancel()
                return True
        return False

    async def enqueue(
        self,
        *,
        import_id: int,
        user_id: int,
        options: Optional[ExtractionOptions],
    ) -> None:
        payload = options.model_dump() if options else None
        async with self._lock:
            existing = self._tasks.get(import_id)
            if existing and not existing.done():
                logger.info("拆解任務已在排程中: import_id=%s", import_id)
                return
            task = asyncio.create_task(self._run_with_retry(import_id, user_id, payload))
            self._tasks[import_id] = task

    async def _run_with_retry(
        self,
        import_id: int,
        user_id: int,
        options_payload: Optional[Dict[str, Any]],
    ) -> None:
        attempts = 0
        try:
            while True:
                try:
                    async with self._semaphore:
                        from ..db.session import AsyncSessionLocal

                        async with AsyncSessionLocal() as session:
                            from .novel_import_service import NovelImportService

                            service = NovelImportService(session)
                            options = ExtractionOptions(**options_payload) if options_payload else None
                            await service._perform_extraction(
                                import_id,
                                user_id=user_id,
                                options=options,
                            )
                    return
                except Exception as exc:  # pragma: no cover - 主要用于運行時記錄
                    attempts += 1
                    logger.exception("拆解任務失敗: import_id=%s attempts=%s", import_id, attempts)
                    if attempts > settings.extraction_retry_limit:
                        raise
                    await asyncio.sleep(settings.extraction_retry_delay_seconds)
        finally:
            async with self._lock:
                self._tasks.pop(import_id, None)


extraction_task_manager = ExtractionTaskManager()
