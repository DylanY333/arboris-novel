from __future__ import annotations

import pytest

from app.models.user import User
from app.schemas.resource_library import ExtractionOptions
from app.services.novel_extraction_service import ProgressUpdate
from app.services.novel_import_service import NovelImportService
from app.services.extraction_orchestrator_service import ExtractionPlan, ExtractionTaskPlan


@pytest.mark.asyncio
async def test_perform_extraction_updates_progress(db_session, monkeypatch):
    # 建立測試用使用者
    user = User(username="tester_progress", hashed_password="hashed")
    db_session.add(user)
    await db_session.commit()
    await db_session.refresh(user)

    service = NovelImportService(db_session)
    record = await service.repo.create_novel_import(
        user_id=user.id,
        project_id=None,
        filename="demo.txt",
        file_size=12,
        file_format="txt",
        original_content="第一章 測試內容",
        extraction_status="pending",
    )
    await db_session.commit()

    plan = ExtractionPlan(
        chunks=("chunk1", "chunk2", "chunk3"),
        chunk_hashes=["h1", "h2", "h3"],
        tasks=[ExtractionTaskPlan(dimension="characters", prompt_name="character_extraction", total_chunks=3, cached_chunks=0)],
    )

    async def fake_build_plan(text, options):
        return plan

    async def fake_execute_plan(
        plan_obj,
        *,
        text,
        user_id,
        progress_callback,
        dimension_callback=None,
        project_id=None,
        chapter_id=None,
    ):
        if dimension_callback:
            await dimension_callback("characters", "started", None, None)
        if progress_callback:
            await progress_callback(ProgressUpdate(prompt_name="demo", total_chunks=3, completed_chunks=0))
            for idx in range(1, 4):
                await progress_callback(ProgressUpdate(prompt_name="demo", total_chunks=3, completed_chunks=idx))
        result = {"characters": [{"name": "測試角色"}]}
        if dimension_callback:
            await dimension_callback("characters", "completed", result["characters"], None)
        return result

    monkeypatch.setattr(service.orchestrator, "build_plan", fake_build_plan)
    monkeypatch.setattr(service.orchestrator, "execute_plan", fake_execute_plan)
    async def fake_novel_decomp_runtime_chain(*, record):
        return {
            "status": "completed",
            "invariant_id": "NS-DATA-INGEST-INVARIANT-001",
            "canonical_ingest_path": "backend/app/services/rag/ingest_pipeline.py::run_ingest_pipeline",
            "documents_prepared": 3,
            "ingest_report": {"total_documents": 3, "total_chunks": 3, "success": True},
        }

    monkeypatch.setattr(service, "_run_novel_decomp_runtime_chain", fake_novel_decomp_runtime_chain)

    updated = await service._perform_extraction(record.id, user_id=user.id, options=ExtractionOptions())

    assert updated.extraction_status == "completed"
    assert updated.progress_percent == 100
    assert updated.total_chunks == 3
    assert updated.current_chunk == 3
    assert updated.extraction_result["novel_decomp"]["status"] == "completed"
