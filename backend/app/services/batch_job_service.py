from __future__ import annotations

import io
import logging
from datetime import datetime
from pathlib import Path
from typing import Optional

from starlette.datastructures import UploadFile

from ..models import BatchJob, BatchJobItem, User
from ..repositories.batch_job_repository import BatchJobRepository
from ..schemas.material import MaterialCreate
from ..schemas.resource_library import ExtractionOptions
from ..services.material_service import MaterialService
from ..services.novel_import_service import NovelImportService
from ..services.file_processor_service import FileProcessorService
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession


logger = logging.getLogger(__name__)

STORAGE_ROOT = Path(__file__).resolve().parents[2] / "storage" / "batch_jobs"


class _ServiceUser:
    def __init__(self, user: User):
        self.id = user.id
        self.is_admin = bool(user.is_admin)


class BatchJobService:
    def __init__(self, session: AsyncSession):
        self.session = session
        self.repo = BatchJobRepository(session)
        self.file_processor = FileProcessorService()
        self.material_service = MaterialService(session)
        self.novel_service = NovelImportService(session)

    async def create_job(self, *, user_id: int, job_type: str, target_options: Optional[dict] = None) -> BatchJob:
        job = await self.repo.create_job(
            user_id=user_id,
            job_type=job_type,
            target_options=target_options or {},
        )
        await self.session.commit()
        await self.session.refresh(job)
        return job

    async def list_jobs(self, user_id: int) -> list[BatchJob]:
        return await self.repo.list_jobs(user_id)

    async def get_job(self, job_id: int) -> Optional[BatchJob]:
        return await self.repo.get_job(job_id)

    async def list_items(self, job_id: int, limit: int = 5) -> list[BatchJobItem]:
        stmt = (
            select(BatchJobItem)
            .where(BatchJobItem.job_id == job_id)
            .order_by(BatchJobItem.sequence_no.desc())
        )
        if limit:
            stmt = stmt.limit(limit)
        result = await self.session.execute(stmt)
        # 反轉以保持 sequence 由小到大顯示
        items = list(result.scalars().all())
        return list(reversed(items)) if limit else items

    async def cancel_job(self, job: BatchJob) -> BatchJob:
        job.status = "canceled"
        job.finished_at = datetime.utcnow()
        await self.session.commit()
        await self.session.refresh(job)
        return job

    async def add_item_from_upload(self, job: BatchJob, upload: UploadFile) -> BatchJobItem:
        sequence_no = await self.repo.next_sequence(job.id)
        storage_path = self._storage_path(job.id, sequence_no, upload.filename)
        storage_path.parent.mkdir(parents=True, exist_ok=True)
        data = await upload.read()
        storage_path.write_bytes(data)
        item = await self.repo.create_item(
            job_id=job.id,
            sequence_no=sequence_no,
            filename=upload.filename or f"item-{sequence_no}",
            file_size=len(data),
            mime_type=upload.content_type,
            storage_path=str(storage_path),
        )
        job.total_items += 1
        if job.status in {"completed", "failed"}:
            job.status = "queued"
            job.finished_at = None
        await self.session.commit()
        await self.session.refresh(item)
        return item

    async def add_item_from_path(self, job: BatchJob, file_path: Path) -> BatchJobItem:
        sequence_no = await self.repo.next_sequence(job.id)
        storage_path = self._storage_path(job.id, sequence_no, file_path.name)
        storage_path.parent.mkdir(parents=True, exist_ok=True)
        data = file_path.read_bytes()
        storage_path.write_bytes(data)
        item = await self.repo.create_item(
            job_id=job.id,
            sequence_no=sequence_no,
            filename=file_path.name,
            file_size=len(data),
            storage_path=str(storage_path),
        )
        job.total_items += 1
        if job.status in {"completed", "failed"}:
            job.status = "queued"
            job.finished_at = None
        await self.session.commit()
        await self.session.refresh(item)
        return item

    async def process_job(self, job_id: int) -> None:
        job = await self.repo.get_job(job_id)
        if not job:
            return
        if job.status in {"canceled", "completed"}:
            return
        if job.total_items == 0:
            job.status = "completed"
            job.finished_at = datetime.utcnow()
            await self.session.commit()
            return

        if job.started_at is None:
            job.started_at = datetime.utcnow()
        job.status = "processing"
        await self.session.commit()

        while True:
            item = await self.repo.fetch_next_item(job.id)
            if not item:
                break
            await self._process_single_item(job, item)

        counts = await self.repo.count_items_by_status(job.id)
        job.success_count = counts.get("completed", 0)
        job.fail_count = counts.get("failed", 0)
        job.processed_items = job.success_count + job.fail_count
        if job.fail_count and job.success_count == 0:
            job.status = "failed"
        elif job.fail_count:
            job.status = "completed"
        else:
            job.status = "completed"
        job.finished_at = datetime.utcnow()
        await self.session.commit()

    async def _process_single_item(self, job: BatchJob, item: BatchJobItem) -> None:
        now = datetime.utcnow()
        item.status = "processing"
        item.started_at = now
        await self.session.commit()

        try:
            if job.job_type == "novel":
                await self._handle_novel_item(job, item)
            elif job.job_type == "material":
                await self._handle_material_item(job, item)
            elif job.job_type == "novel_analysis":
                await self._handle_novel_analysis_item(job, item)
            elif job.job_type == "shadow_test":
                await self._handle_shadow_test_item(job, item)
            else:
                raise ValueError(f"未知的 job_type: {job.job_type}")
            item.status = "completed"
            item.finished_at = datetime.utcnow()
        except Exception as exc:
            logger.exception("批次項目處理失敗 job=%s item=%s", job.id, item.id)
            item.status = "failed"
            item.error_message = str(exc)[:1000]
            item.finished_at = datetime.utcnow()
        finally:
            await self.session.commit()

    async def _handle_novel_item(self, job: BatchJob, item: BatchJobItem) -> None:
        data = Path(item.storage_path).read_bytes()
        upload = self._to_upload_file(data, item.filename)
        options = job.target_options or {}
        extraction_raw = options.get("extraction_options") or {}
        extraction_options = ExtractionOptions(**extraction_raw)
        auto_extract = options.get("auto_extract", True)
        project_id = options.get("project_id")

        result = await self.novel_service.upload_file(
            user_id=job.user_id,
            file=upload,
            project_id=project_id,
            auto_extract=auto_extract,
            options=extraction_options,
        )
        item.result_reference = f"novel_import:{result.id}"

    async def _handle_material_item(self, job: BatchJob, item: BatchJobItem) -> None:
        data = Path(item.storage_path).read_bytes()
        upload = self._to_upload_file(data, item.filename)
        processed = await self.file_processor.process_uploaded_file(upload)
        user = await self.session.get(User, job.user_id)
        if not user:
            raise ValueError("使用者不存在")
        user_accessor = _ServiceUser(user)
        options = job.target_options or {}
        summary = processed.text[:200] if processed.text else None
        title_base = Path(item.filename).stem or "素材"
        payload = MaterialCreate(
            title=options.get("title_prefix", "") + title_base,
            summary=summary,
            content=processed.text,
            category_id=options.get("category_id"),
            source=options.get("source"),
            source_type=options.get("source_type"),
            imported_from="batch_upload",
            tags=options.get("tags"),
            status=options.get("status", "draft"),
            is_public=options.get("is_public", False),
        )
        created = await self.material_service.create_material(payload, user_accessor)
        item.result_reference = f"material:{created.id}"

    async def _handle_novel_analysis_item(self, job: BatchJob, item: BatchJobItem) -> None:
        """針對既有小說檔案進行自動拆解分析，邏輯與小說導入類似但強制觸發拆解。"""
        data = Path(item.storage_path).read_bytes()
        upload = self._to_upload_file(data, item.filename)
        options = job.target_options or {}
        extraction_raw = options.get("extraction_options") or {}
        extraction_options = ExtractionOptions(**extraction_raw)
        project_id = options.get("project_id")

        result = await self.novel_service.upload_file(
            user_id=job.user_id,
            file=upload,
            project_id=project_id,
            auto_extract=True,
            options=extraction_options,
        )
        item.result_reference = f"novel_analysis:{result.id}"

    async def _handle_shadow_test_item(self, job: BatchJob, item: BatchJobItem) -> None:
        """
        Shadow test 目前僅記錄檔案與目標設定，不做外部呼叫，以避免長時間阻塞。
        未來可在此掛勾 ModelCouncil 的 shadow_test 流程。
        """
        item.result_reference = f"shadow_test:{item.id}"

    def _storage_path(self, job_id: int, sequence: int, filename: str) -> Path:
        safe_name = Path(filename or f"item-{sequence}").name
        return STORAGE_ROOT / str(job_id) / f"{sequence:05d}_{safe_name}"

    def _to_upload_file(self, data: bytes, filename: str) -> UploadFile:
        buffer = io.BytesIO(data)
        return UploadFile(filename=filename, file=buffer)
