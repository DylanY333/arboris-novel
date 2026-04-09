from __future__ import annotations

import asyncio
import logging
from datetime import datetime
from typing import Any, Dict, List, Optional

from fastapi import HTTPException, UploadFile, status
from sqlalchemy.ext.asyncio import AsyncSession

from ..core.config import settings
from ..models import NovelProject
from ..repositories.resource_library_repository import ResourceLibraryRepository
from ..schemas.rag import ContentType, IngestDocument
from ..schemas.extraction_plan import ExtractionPlanPreview, ExtractionPlanTask
from ..schemas.resource_library import ExtractionOptions, NovelImportRead
from ..schemas.resource_plan import ResourcePlanGenerateRequest
from .file_processor_service import FileProcessorService
from .novel_extraction_service import ProgressUpdate
from .extraction_task_manager import extraction_task_manager
from .extraction_orchestrator_service import ExtractionOrchestratorService
from .ingest.decomp_to_rag_adapter import adapt_decomposition_output
from .ingest.novel_decomp_engine import decompose_novel
from .resource_binder_service import ResourceBinderService
from .mapping_engine import MappingEngine
from .rag.ingest_pipeline import run_ingest_pipeline
from .vector_store_service import DEFAULT_PROJECT_ID


logger = logging.getLogger(__name__)


STATUS_ENTRY_FIELDS = {"status", "updated_at", "error"}
NOVEL_DECOMP_INVARIANT_ID = "NS-DATA-INGEST-INVARIANT-001"
CANONICAL_NOVEL_DECOMP_INGEST_PATH = "backend/app/services/rag/ingest_pipeline.py::run_ingest_pipeline"
EXCLUDED_NOVEL_DECOMP_INGEST_PATHS = [
    "backend/app/services/ingest_pipeline.py",
    "MappingEngine.map_import_to_graphs",
]


class NovelImportService:
    """小說導入與拆解服務。"""

    def __init__(self, session: AsyncSession):
        self.session = session
        self.repo = ResourceLibraryRepository(session)
        self.file_processor = FileProcessorService()
        self.orchestrator = ExtractionOrchestratorService(session)
        self.extraction_service = self.orchestrator.extraction_service
        self.mapping_engine = MappingEngine(session)

    async def upload_file(
        self,
        *,
        user_id: int,
        file: UploadFile,
        project_id: Optional[str],
        auto_extract: bool,
        options: Optional[ExtractionOptions],
    ) -> NovelImportRead:
        if project_id:
            await self._ensure_project_owner(project_id, user_id)

        processed = await self.file_processor.process_uploaded_file(file)
        status_value = "processing" if auto_extract else "pending"
        extraction_options = options or ExtractionOptions()

        record = await self.repo.create_novel_import(
            user_id=user_id,
            project_id=project_id,
            filename=file.filename or "uploaded_file",
            file_size=processed.file_size,
            file_format=processed.file_format,
            original_content=processed.text,
            extraction_status=status_value,
            progress_percent=0,
            current_chunk=0,
            total_chunks=0,
            extraction_result={"options": extraction_options.model_dump()},
        )
        await self.session.commit()
        await self.session.refresh(record)

        if auto_extract:
            logger.info("Enqueue extraction task import_id=%s user_id=%s filename=%s", record.id, user_id, record.filename)
            await extraction_task_manager.enqueue(
                import_id=record.id,
                user_id=user_id,
                options=options,
            )
            await self.session.refresh(record)

        if project_id:
            await self._maybe_generate_plan(project_id=project_id, user_id=user_id)

        return NovelImportRead.model_validate(record)

    async def trigger_extraction(
        self,
        *,
        import_id: int,
        user_id: int,
        options: Optional[ExtractionOptions],
    ) -> NovelImportRead:
        record = await self._perform_extraction(import_id, user_id=user_id, options=options)
        return NovelImportRead.model_validate(record)

    async def cancel_import(self, *, import_id: int, user_id: int, reason: str = "Manually canceled") -> NovelImportRead:
        record = await self.repo.get_novel_import(import_id)
        self._ensure_import_access(record, user_id)
        if record.extraction_status not in {"processing", "pending"}:
            return NovelImportRead.model_validate(record)

        await extraction_task_manager.cancel(import_id)
        await self.repo.update_novel_import(
            record,
            extraction_status="canceled",
            extraction_result={"error": reason},
        )
        await self.session.commit()
        await self.session.refresh(record)
        return NovelImportRead.model_validate(record)

    async def preview_plan(
        self,
        *,
        import_id: int,
        user_id: int,
        options: Optional[ExtractionOptions],
    ) -> ExtractionPlanPreview:
        record = await self.repo.get_novel_import(import_id)
        self._ensure_import_access(record, user_id)
        if not record.original_content:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="原始文本缺失，無法產生預覽")

        effective_options = options or ExtractionOptions()
        plan = await self.orchestrator.build_plan(record.original_content, effective_options)

        tasks: List[ExtractionPlanTask] = []
        for task in plan.tasks:
            new_chunks = max(task.total_chunks - task.cached_chunks, 0)
            tasks.append(
                ExtractionPlanTask(
                    dimension=task.dimension,
                    prompt_name=task.prompt_name,
                    total_chunks=task.total_chunks,
                    cached_chunks=task.cached_chunks,
                    new_chunks=new_chunks,
                    needs_llm=new_chunks > 0,
                )
            )

        expected_requests = plan.total_chunks
        cached_requests = plan.cached_chunks
        new_requests = max(expected_requests - cached_requests, 0)

        return ExtractionPlanPreview(
            import_id=import_id,
            chunk_count=len(plan.chunks),
            expected_requests=expected_requests,
            cached_requests=cached_requests,
            new_requests=new_requests,
            tasks=tasks,
        )

    async def get_import(self, import_id: int, user_id: int) -> NovelImportRead:
        record = await self.repo.get_novel_import(import_id)
        self._ensure_import_access(record, user_id)
        return NovelImportRead.model_validate(record)

    async def list_imports(self, user_id: int) -> List[NovelImportRead]:
        records = await self.repo.list_novel_imports(user_id)
        return [NovelImportRead.model_validate(item) for item in records]

    async def resume_pending_imports(self) -> None:
        """應用啟動時恢復 pending/processing 的拆解任務。"""
        pending_records = await self.repo.list_imports_by_status(statuses=["pending", "processing"])
        for record in pending_records:
            options_payload = None
            if record.extraction_result and isinstance(record.extraction_result, dict):
                options_payload = record.extraction_result.get("options")
            options = ExtractionOptions(**options_payload) if options_payload else None
            await extraction_task_manager.enqueue(
                import_id=record.id,
                user_id=record.user_id or 0,
                options=options,
            )

    async def reset_partial_results(self, *, import_id: int, user_id: int) -> NovelImportRead:
        record = await self.repo.get_novel_import(import_id)
        self._ensure_import_access(record, user_id)
        await extraction_task_manager.cancel(import_id)
        await self.repo.update_novel_import(
            record,
            extraction_status="pending",
            extraction_result=None,
            dimension_status=None,
            progress_percent=0,
            current_chunk=0,
            total_chunks=0,
            new_chunk_count=0,
            cached_chunk_count=0,
        )
        await self.session.commit()
        await self.session.refresh(record)
        return NovelImportRead.model_validate(record)

    async def _maybe_generate_plan(self, *, project_id: Optional[str], user_id: int) -> None:
        if not project_id or not settings.enable_resource_binder:
            return
        binder = ResourceBinderService(self.session)
        payload = ResourcePlanGenerateRequest(project_id=project_id, chapter_id=None, force_refresh=False)
        try:
            await binder.generate_plan(user_id, payload)
        except HTTPException as exc:
            logger.debug("ResourceBinder 自動生成被跳過: %s", exc.detail)
        except Exception as exc:
            logger.debug("ResourceBinder 自動生成失敗: %s", exc)

    # ------------------------------------------------------------------
    # 私有流程
    # ------------------------------------------------------------------
    async def _perform_extraction(
        self,
        import_id: int,
        *,
        user_id: int,
        options: Optional[ExtractionOptions],
    ):
        record = await self.repo.get_novel_import(import_id)
        self._ensure_import_access(record, user_id)
        if not record.original_content:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="原始文本缺失，無法拆解")

        effective_options = options or ExtractionOptions()
        logger.info("Start extraction import_id=%s user_id=%s status=%s", import_id, user_id, record.extraction_status)
        session_lock = asyncio.Lock()
        extraction_result: Dict[str, Any] = {}
        await self.repo.update_novel_import(
            record,
            extraction_status="processing",
            progress_percent=0,
            current_chunk=0,
            total_chunks=0,
            extraction_result={"options": effective_options.model_dump()},
        )
        await self.session.commit()

        tracker = _ImportProgressReporter(self.repo, record, self.session, session_lock=session_lock)

        class _ProgressCallbackProxy:
            def __init__(self, target):
                self.target = target
                if self.target and not hasattr(self.target, "total"):
                    setattr(self.target, "total", 0)
                if self.target and not hasattr(self.target, "chunk_index"):
                    setattr(self.target, "chunk_index", 0)

            async def __call__(self, update: ProgressUpdate) -> None:
                if callable(self.target):
                    await self.target(update)
                elif hasattr(self.target, "update") and callable(self.target.update):
                    self.target.update(update.completed_chunks, update.total_chunks)

            def update(self, chunk_index: int, total: int) -> None:
                if hasattr(self.target, "update") and callable(self.target.update):
                    self.target.update(chunk_index, total)

        progress_callback = _ProgressCallbackProxy(tracker) if tracker else None

        try:
            plan = await self.orchestrator.build_plan(record.original_content, effective_options)
            dimensions = [task.dimension for task in plan.tasks]
            if dimensions:
                await self._initialize_dimension_tracking(record, dimensions)

            async def dimension_callback(dimension: str, phase: str, payload: Optional[Any], error: Optional[str]) -> None:
                async with session_lock:
                    if phase == "started":
                        await self._update_dimension_state(record, dimension, "processing")
                    elif phase == "completed":
                        await self._finalize_dimension(record, dimension, payload)
                    elif phase == "failed":
                        await self._update_dimension_state(record, dimension, "failed", error=error)

            extraction_result = await self.orchestrator.execute_plan(
                plan,
                text=record.original_content,
                user_id=user_id,
                project_id=record.project_id,
                chapter_id=None,
                progress_callback=progress_callback,
                dimension_callback=dimension_callback if dimensions else None,
            )
            extraction_result = dict(extraction_result or {})
            extraction_result["novel_decomp"] = await self._run_novel_decomp_runtime_chain(record=record)
        except HTTPException as exc:
            await self.session.rollback()
            async with session_lock:
                await self._mark_failed(record, exc.detail, extraction_result=extraction_result)
            raise
        except Exception as exc:  # pragma: no cover - 運行期保護
            logger.exception("Unexpected extraction failure import_id=%s user_id=%s", import_id, user_id)
            await self.session.rollback()
            async with session_lock:
                await self._mark_failed(record, str(exc), extraction_result=extraction_result)
            raise
        total_chunks, completed_chunks, last_percent = tracker.snapshot()
        new_chunks, cached_chunks = tracker.chunk_stats()
        final_total = total_chunks if total_chunks else completed_chunks
        final_percent = 100 if final_total else max(last_percent, 0)
        await self.repo.update_novel_import(
            record,
            extraction_status="completed",
            extraction_result=extraction_result,
            total_chunks=final_total,
            current_chunk=final_total,
            progress_percent=final_percent or 100,
            new_chunk_count=new_chunks,
            cached_chunk_count=cached_chunks,
        )
        await self.session.commit()
        await self.session.refresh(record)
        # 完成拆解後嘗試寫入劇情/關係圖，失敗不阻塞導入
        try:
            mapping_stats = await self.mapping_engine.map_import_to_graphs(import_id=record.id, project_id=record.project_id)
            extraction_result = record.extraction_result or {}
            extraction_result["mapping"] = mapping_stats
            await self.repo.update_novel_import(record, extraction_result=extraction_result)
            await self.session.commit()
            await self.session.refresh(record)
        except Exception as exc:  # pragma: no cover - 保底防禦
            logger.warning("MappingEngine 處理導入結果失敗 import_id=%s: %s", record.id, exc)
        logger.info(
            "Extraction completed import_id=%s user_id=%s total_chunks=%s new_chunks=%s cached_chunks=%s",
            import_id,
            user_id,
            final_total,
            new_chunks,
            cached_chunks,
        )
        return record

    async def _run_novel_decomp_runtime_chain(self, *, record) -> Dict[str, Any]:
        target_project = record.project_id or DEFAULT_PROJECT_ID
        target_novel = record.project_id or f"import-{record.id}"
        source_uri = record.filename or f"novel-import-{record.id}"

        decomp_payload = decompose_novel(
            record.original_content or "",
            novel_id=target_novel,
            source_uri=source_uri,
            batch_id=str(record.id),
        )
        decomp_chunks = adapt_decomposition_output(decomp_payload)
        documents = self._build_novel_decomp_ingest_documents(
            record=record,
            target_project=target_project,
            target_novel=target_novel,
            decomp_chunks=decomp_chunks,
        )

        if not documents:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="novel_decomp_runtime_chain_empty_documents",
            )

        report = await run_ingest_pipeline(
            documents,
            project_id=target_project,
            novel_id=target_novel,
        )
        if not report.success or report.total_documents <= 0 or report.total_chunks <= 0:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="novel_decomp_runtime_chain_ingest_failed",
            )

        return {
            "status": "completed",
            "invariant_id": NOVEL_DECOMP_INVARIANT_ID,
            "canonical_ingest_path": CANONICAL_NOVEL_DECOMP_INGEST_PATH,
            "excluded_paths": EXCLUDED_NOVEL_DECOMP_INGEST_PATHS,
            "source_import_id": record.id,
            "project_id": target_project,
            "novel_id": target_novel,
            "decomp_metadata": decomp_payload.get("metadata", {}),
            "documents_prepared": len(documents),
            "ingest_report": report.model_dump(),
        }

    def _build_novel_decomp_ingest_documents(
        self,
        *,
        record,
        target_project: str,
        target_novel: str,
        decomp_chunks,
    ) -> List[IngestDocument]:
        documents: List[IngestDocument] = []
        for idx, chunk in enumerate(decomp_chunks):
            lineage = dict((chunk.metadata.extra or {}).get("lineage") or {})
            metadata = {
                "project_id": target_project,
                "novel_id": target_novel,
                "import_id": record.id,
                "filename": record.filename,
                "ingest_source": "novel_decomp",
                "ingest_invariant": NOVEL_DECOMP_INVARIANT_ID,
                "source_path": chunk.metadata.source_path or record.filename,
                "chapter_id": (chunk.metadata.extra or {}).get("chapter_id"),
                "scene_id": (chunk.metadata.extra or {}).get("scene_id"),
                "segment_id": (chunk.metadata.extra or {}).get("segment_id"),
                "lineage": lineage,
                "chunk_index": chunk.chunk_index if chunk.chunk_index is not None else idx,
            }
            documents.append(
                IngestDocument(
                    id=f"novel-import-{record.id}:{chunk.id}",
                    project_id=target_project,
                    novel_id=target_novel,
                    content=chunk.text,
                    content_type=ContentType.TEXT,
                    metadata=metadata,
                )
            )
        return documents

    async def _mark_failed(self, record, reason: Optional[str], *, extraction_result: Optional[Dict[str, Any]] = None) -> None:
        message = (reason or "未知錯誤")[:500]
        status_map = self._clone_dimension_status(record)
        changed = False
        for key, entry in status_map.items():
            status_value = entry.get("status")
            if status_value in {"pending", "processing"}:
                status_map[key] = self._dimension_status_entry("failed", message)
                changed = True
        update_kwargs: Dict[str, Any] = {
            "extraction_status": "failed",
            "extraction_result": {
                **(extraction_result or {}),
                "error": message,
            },
        }
        if changed:
            update_kwargs["dimension_status"] = status_map
        await self.repo.update_novel_import(record, **update_kwargs)
        await self.session.commit()
        await self.session.refresh(record)

    async def _initialize_dimension_tracking(self, record, dimensions: List[str]) -> None:
        statuses = {dimension: self._dimension_status_entry("pending") for dimension in dimensions}
        await self.repo.update_novel_import(
            record,
            dimension_status=statuses,
            extraction_result={},
        )
        await self.session.commit()
        await self.session.refresh(record)

    async def _update_dimension_state(self, record, dimension: str, status: str, *, error: Optional[str] = None) -> None:
        status_map = self._clone_dimension_status(record)
        status_map[dimension] = self._dimension_status_entry(status, error)
        await self.repo.update_novel_import(record, dimension_status=status_map)
        await self.session.commit()
        await self.session.refresh(record)

    async def _finalize_dimension(self, record, dimension: str, payload: Optional[Any]) -> None:
        status_map = self._clone_dimension_status(record)
        status_map[dimension] = self._dimension_status_entry("completed")
        result_payload = dict(record.extraction_result or {})
        result_payload[dimension] = payload
        await self.repo.update_novel_import(
            record,
            dimension_status=status_map,
            extraction_result=result_payload,
        )
        await self.session.commit()
        await self.session.refresh(record)

    def _clone_dimension_status(self, record) -> Dict[str, Dict[str, Any]]:
        # 避免在回滾後觸發懶載入導致 MissingGreenlet，盡量使用已存在的值。
        try:
            raw = getattr(record, "__dict__", {}).get("dimension_status") or record.dimension_status or {}
        except AttributeError:
            raw = getattr(record, "__dict__", {}).get("dimension_status") or {}
        cloned: Dict[str, Dict[str, Any]] = {}
        for key, value in raw.items():
            if isinstance(value, dict):
                cloned[key] = {k: value.get(k) for k in STATUS_ENTRY_FIELDS if k in value}
            else:
                cloned[key] = self._dimension_status_entry(str(value))
        return cloned

    def _dimension_status_entry(self, status: str, error: Optional[str] = None) -> Dict[str, Any]:
        entry: Dict[str, Any] = {
            "status": status,
            "updated_at": datetime.utcnow().isoformat(),
        }
        if error:
            entry["error"] = error[:500]
        return entry

    async def _ensure_project_owner(self, project_id: str, user_id: int) -> None:
        project = await self.session.get(NovelProject, project_id)
        if not project:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="項目不存在")
        if project.user_id != user_id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="無權使用該項目")

    def _ensure_import_access(self, record, user_id: int) -> None:
        if not record:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="導入記錄不存在")
        if record.user_id != user_id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="無權操作該導入記錄")
class _ImportProgressReporter:
    """負責在拆解過程中更新進度欄位。"""

    def __init__(
        self,
        repo: ResourceLibraryRepository,
        record,
        session: AsyncSession,
        *,
        session_lock: Optional[asyncio.Lock] = None,
    ):
        self.repo = repo
        self.record = record
        self.session = session
        self._session_lock = session_lock or asyncio.Lock()
        self._totals: Dict[str, int] = {}
        self._completed: Dict[str, int] = {}
        self.total: int = 0
        self.completed: int = 0
        self._last_total: int = 0
        self._last_percent: int = -1
        self.new_chunks: int = 0
        self.cached_chunks: int = 0
        self._lock = asyncio.Lock()

    async def __call__(self, update: ProgressUpdate) -> None:
        async with self._lock:
            if update.total_chunks:
                self._totals[update.prompt_name] = update.total_chunks
            self._completed[update.prompt_name] = min(update.completed_chunks, update.total_chunks)

            if update.from_cache:
                self.cached_chunks += 1
            else:
                self.new_chunks += 1

            self.total = sum(self._totals.values())
            self.completed = sum(self._completed.get(name, 0) for name in self._totals)
            percent = int(self.completed * 100 / self.total) if self.total else 0

            if self.total == self._last_total and percent == self._last_percent:
                return

            self._last_total = self.total
            self._last_percent = percent
            async with self._session_lock:
                await self.repo.update_novel_import(
                    self.record,
                    total_chunks=self.total,
                    current_chunk=self.completed,
                    progress_percent=percent,
                    new_chunk_count=self.new_chunks,
                    cached_chunk_count=self.cached_chunks,
                )
                await self.session.commit()

    def snapshot(self) -> tuple[int, int, int]:
        total = self.total or self._last_total or 0
        percent = self._last_percent if self._last_percent >= 0 else 0
        return total, self.completed, percent

    def chunk_stats(self) -> tuple[int, int]:
        return self.new_chunks, self.cached_chunks
