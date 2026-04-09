from __future__ import annotations

import pytest

from app.models.user import User
from app.schemas.rag import DocumentIngestionReport, IngestionReport
from app.services.novel_import_service import (
    CANONICAL_NOVEL_DECOMP_INGEST_PATH,
    NOVEL_DECOMP_INVARIANT_ID,
    NovelImportService,
)


@pytest.mark.asyncio
async def test_novel_decomp_runtime_chain_uses_canonical_ingest_and_preserves_lineage(
    db_session,
    monkeypatch,
):
    user = User(username="decomp_chain_user", hashed_password="hashed")
    db_session.add(user)
    await db_session.commit()
    await db_session.refresh(user)

    service = NovelImportService(db_session)
    record = await service.repo.create_novel_import(
        user_id=user.id,
        project_id="proj-decomp",
        filename="novel.txt",
        file_size=128,
        file_format="txt",
        original_content=(
            "第一章 风起\n\n"
            "她站在桥上望着雾色河面，想起那封没有署名的信。\n\n"
            "第二章 入夜\n\n"
            "脚步声在走廊尽头停下，门把轻轻转动。"
        ),
        extraction_status="pending",
    )
    await db_session.commit()

    captured = {}

    async def fake_run_ingest_pipeline(documents, *, project_id=None, novel_id=None):
        captured["documents"] = documents
        captured["project_id"] = project_id
        captured["novel_id"] = novel_id
        return IngestionReport(
            project_id=project_id,
            novel_id=novel_id,
            total_documents=len(documents),
            total_chunks=len(documents),
            total_embedded=len(documents),
            total_from_cache=0,
            total_skipped_duplicate=0,
            documents=[
                DocumentIngestionReport(
                    document_id=doc.id,
                    project_id=doc.project_id,
                    novel_id=doc.novel_id,
                    num_chunks=1,
                    num_embedded=1,
                    num_from_cache=0,
                    num_skipped_duplicate=0,
                    errors=[],
                )
                for doc in documents
            ],
            success=True,
            error=None,
        )

    monkeypatch.setattr(
        "app.services.novel_import_service.run_ingest_pipeline",
        fake_run_ingest_pipeline,
    )

    result = await service._run_novel_decomp_runtime_chain(record=record)

    assert result["status"] == "completed"
    assert result["invariant_id"] == NOVEL_DECOMP_INVARIANT_ID
    assert result["canonical_ingest_path"] == CANONICAL_NOVEL_DECOMP_INGEST_PATH
    assert result["documents_prepared"] == len(captured["documents"])
    assert captured["project_id"] == "proj-decomp"
    assert captured["novel_id"] == "proj-decomp"
    assert captured["documents"], "novel_decomp must emit ingest documents"

    first = captured["documents"][0]
    assert first.metadata["ingest_invariant"] == NOVEL_DECOMP_INVARIANT_ID
    assert first.metadata["ingest_source"] == "novel_decomp"
    assert first.metadata["chapter_id"] is not None
    assert first.metadata["scene_id"] is not None
    assert first.metadata["segment_id"] is not None
    assert first.metadata["lineage"]["segment_id"] == first.metadata["segment_id"]
    assert first.metadata["source_path"] == "novel.txt"
    assert result["ingest_report"]["total_documents"] == len(captured["documents"])
    assert result["ingest_report"]["total_chunks"] == len(captured["documents"])
