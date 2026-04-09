from __future__ import annotations

import pytest

from app.models.user import User
from app.schemas.resource_library import ExtractionOptions
from app.services.extraction_orchestrator_service import ExtractionPlan, ExtractionTaskPlan
from app.services.novel_import_service import NovelImportService


@pytest.mark.asyncio
async def test_partial_dimension_results_are_saved(db_session, monkeypatch):
    user = User(username="partial_user", hashed_password="hashed")
    db_session.add(user)
    await db_session.commit()
    await db_session.refresh(user)

    service = NovelImportService(db_session)
    record = await service.repo.create_novel_import(
        user_id=user.id,
        project_id=None,
        filename="demo.txt",
        file_size=20,
        file_format="txt",
        original_content="第一章 測試內容",
        extraction_status="pending",
    )
    await db_session.commit()

    plan = ExtractionPlan(
        chunks=("chunk1", "chunk2"),
        chunk_hashes=["h1", "h2"],
        tasks=[
            ExtractionTaskPlan(dimension="characters", prompt_name="character_extraction", total_chunks=2, cached_chunks=0),
            ExtractionTaskPlan(dimension="world_settings", prompt_name="world_extraction", total_chunks=2, cached_chunks=0),
        ],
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
        if dimension_callback:
            await dimension_callback("characters", "completed", [{"name": "角色A"}], None)
            await dimension_callback("world_settings", "started", None, None)
        if dimension_callback:
            await dimension_callback("world_settings", "completed", [{"name": "世界A"}], None)
        return {"characters": [{"name": "角色A"}], "world_settings": [{"name": "世界A"}]}

    monkeypatch.setattr(service.orchestrator, "build_plan", fake_build_plan)
    monkeypatch.setattr(service.orchestrator, "execute_plan", fake_execute_plan)
    async def fake_novel_decomp_runtime_chain(*, record):
        return {
            "status": "completed",
            "invariant_id": "NS-DATA-INGEST-INVARIANT-001",
            "canonical_ingest_path": "backend/app/services/rag/ingest_pipeline.py::run_ingest_pipeline",
            "documents_prepared": 2,
            "ingest_report": {"total_documents": 2, "total_chunks": 2, "success": True},
        }

    monkeypatch.setattr(service, "_run_novel_decomp_runtime_chain", fake_novel_decomp_runtime_chain)

    updated = await service._perform_extraction(record.id, user_id=user.id, options=ExtractionOptions())

    assert updated.extraction_result["characters"][0]["name"] == "角色A"
    assert updated.extraction_result["world_settings"][0]["name"] == "世界A"
    assert updated.extraction_result["novel_decomp"]["canonical_ingest_path"].endswith("run_ingest_pipeline")
    assert updated.dimension_status["characters"]["status"] == "completed"
    assert updated.dimension_status["world_settings"]["status"] == "completed"


@pytest.mark.asyncio
async def test_reset_partial_results(db_session):
    user = User(username="reset_user", hashed_password="hashed")
    db_session.add(user)
    await db_session.commit()
    await db_session.refresh(user)

    service = NovelImportService(db_session)
    record = await service.repo.create_novel_import(
        user_id=user.id,
        project_id=None,
        filename="demo.txt",
        file_size=20,
        file_format="txt",
        original_content="章節",
        extraction_status="processing",
        extraction_result={"characters": [{"name": "暫存角色"}]},
    )
    record.dimension_status = {"characters": {"status": "processing"}}
    await db_session.commit()

    refreshed = await service.reset_partial_results(import_id=record.id, user_id=user.id)

    assert refreshed.extraction_status == "pending"
    assert refreshed.extraction_result is None
    assert refreshed.dimension_status is None
    assert refreshed.progress_percent == 0
