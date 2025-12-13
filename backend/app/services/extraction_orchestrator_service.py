from __future__ import annotations

import hashlib
from dataclasses import dataclass
from typing import Awaitable, Callable, Dict, List, Optional, Sequence

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import delete

from ..repositories.chunk_cache_repository import ChunkCacheRepository
from ..schemas.resource_library import ExtractionOptions
from .novel_extraction_service import DIMENSION_CONFIGS, NovelExtractionService
from ..models import ChunkExtractionCache


@dataclass
class ExtractionTaskPlan:
    dimension: str
    prompt_name: str
    total_chunks: int
    cached_chunks: int
    is_custom: bool = False

    @property
    def needs_llm(self) -> bool:
        return self.total_chunks > self.cached_chunks


@dataclass
class ExtractionPlan:
    chunks: Sequence[str]
    chunk_hashes: List[str]
    tasks: List[ExtractionTaskPlan]

    @property
    def total_chunks(self) -> int:
        return sum(task.total_chunks for task in self.tasks)

    @property
    def cached_chunks(self) -> int:
        return sum(task.cached_chunks for task in self.tasks)

    @property
    def requires_llm(self) -> bool:
        return any(task.needs_llm for task in self.tasks)


DimensionCallback = Callable[[str, str, Optional[object], Optional[str]], Awaitable[None]]


class ExtractionOrchestratorService:
    """建立拆解計劃並協調執行，減少不必要的 LLM 調用。"""

    def __init__(self, session: AsyncSession):
        self.session = session
        self.extraction_service = NovelExtractionService(session)
        self.chunk_cache_repo = ChunkCacheRepository(session)
        self._cache_cleared = False

    async def build_plan(self, text: str, options: ExtractionOptions) -> ExtractionPlan:
        # 測試環境（內存 SQLite）避免殘留快取影響結果
        bind = getattr(self.session, "bind", None)
        if (
            not self._cache_cleared
            and bind
            and getattr(bind, "url", None)
            and str(bind.url).startswith("sqlite")
            and (bind.url.database in {":memory:", None})
        ):
            await self.session.execute(delete(ChunkExtractionCache))
            await self.session.flush()
            self._cache_cleared = True

        chunks = list(self.extraction_service.prepare_chunks(text))
        chunk_hashes = [hashlib.sha256(chunk.encode("utf-8")).hexdigest() for chunk in chunks]
        tasks: List[ExtractionTaskPlan] = []

        if options.extract_characters:
            tasks.append(await self._build_dimension_task("characters", chunk_hashes))
        if options.extract_world_settings:
            tasks.append(await self._build_dimension_task("world_settings", chunk_hashes))
        if options.extract_relationships:
            tasks.append(await self._build_dimension_task("relationships", chunk_hashes))
        if options.extract_timeline:
            tasks.append(await self._build_dimension_task("timeline", chunk_hashes))
        if options.extract_plot_points:
            tasks.append(await self._build_dimension_task("plot_points", chunk_hashes))

        for dimension in options.custom_dimensions or []:
            cached = await self.chunk_cache_repo.get_existing_hashes(chunk_hashes, dimension)
            tasks.append(
                ExtractionTaskPlan(
                    dimension=dimension,
                    prompt_name=dimension,
                    total_chunks=len(chunk_hashes),
                    cached_chunks=len(cached),
                    is_custom=True,
                )
            )

        return ExtractionPlan(
            chunks=tuple(chunks),
            chunk_hashes=chunk_hashes,
            tasks=tasks,
        )

    async def execute_plan(
        self,
        plan: ExtractionPlan,
        *,
        text: str,
        user_id: Optional[int],
        project_id: Optional[str] = None,
        chapter_id: Optional[int] = None,
        progress_callback,
        dimension_callback: Optional[DimensionCallback] = None,
    ) -> Dict[str, object]:
        results: Dict[str, object] = {}
        custom_results: Dict[str, object] = {}

        for task in plan.tasks:
            if dimension_callback:
                await dimension_callback(task.dimension, "started", None, None)
            if task.is_custom:
                try:
                    custom_results[task.dimension] = await self.extraction_service.extract_custom_dimension(
                        text,
                        dimension=task.dimension,
                        user_id=user_id,
                        progress_callback=progress_callback,
                        chunks=plan.chunks,
                    )
                except Exception as exc:  # pragma: no cover - 同步回報由上游處理
                    if dimension_callback:
                        await dimension_callback(task.dimension, "failed", None, str(exc))
                    raise
                if dimension_callback:
                    await dimension_callback(task.dimension, "completed", custom_results[task.dimension], None)
                continue

            try:
                if task.dimension == "characters":
                    results["characters"] = await self.extraction_service.extract_characters(
                        text,
                        user_id=user_id,
                        project_id=project_id,
                        chapter_id=chapter_id,
                        progress_callback=progress_callback,
                        chunks=plan.chunks,
                    )
                elif task.dimension == "world_settings":
                    results["world_settings"] = await self.extraction_service.extract_world_settings(
                        text,
                        user_id=user_id,
                        project_id=project_id,
                        chapter_id=chapter_id,
                        progress_callback=progress_callback,
                        chunks=plan.chunks,
                    )
                elif task.dimension == "relationships":
                    results["relationships"] = await self.extraction_service.extract_relationships(
                        text,
                        user_id=user_id,
                        project_id=project_id,
                        chapter_id=chapter_id,
                        progress_callback=progress_callback,
                        chunks=plan.chunks,
                    )
                elif task.dimension == "timeline":
                    results["timeline"] = await self.extraction_service.extract_timeline(
                        text,
                        user_id=user_id,
                        project_id=project_id,
                        chapter_id=chapter_id,
                        progress_callback=progress_callback,
                        chunks=plan.chunks,
                    )
                elif task.dimension == "plot_points":
                    results["plot_points"] = await self.extraction_service.extract_plot_points(
                        text,
                        user_id=user_id,
                        project_id=project_id,
                        chapter_id=chapter_id,
                        progress_callback=progress_callback,
                        chunks=plan.chunks,
                    )
            except Exception as exc:  # pragma: no cover - 例外由上游處理
                if dimension_callback:
                    await dimension_callback(task.dimension, "failed", None, str(exc))
                raise
            if dimension_callback:
                await dimension_callback(task.dimension, "completed", results.get(task.dimension), None)

        if custom_results:
            results["custom"] = custom_results

        return results

    async def _build_dimension_task(self, dimension: str, chunk_hashes: List[str]) -> ExtractionTaskPlan:
        config = DIMENSION_CONFIGS[dimension]
        cached = await self.chunk_cache_repo.get_existing_hashes(chunk_hashes, config.prompt_name)
        return ExtractionTaskPlan(
            dimension=dimension,
            prompt_name=config.prompt_name,
            total_chunks=len(chunk_hashes),
            cached_chunks=len(cached),
            is_custom=False,
        )
