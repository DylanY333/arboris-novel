from __future__ import annotations

import json

import pytest

from app.schemas.resource_library import ExtractionOptions
from app.services.extraction_orchestrator_service import ExtractionOrchestratorService
from app.services.novel_import_service import NovelImportService
from app.repositories.resource_library_repository import ResourceLibraryRepository
from app.models.user import User


@pytest.mark.asyncio
async def test_build_plan_and_execute_with_cache(db_session, monkeypatch):
    orchestrator = ExtractionOrchestratorService(db_session)
    extraction_service = orchestrator.extraction_service

    async def fake_prompt(prompt_name: str):
        return "固定提示"

    call_counter = {"count": 0}

    async def fake_llm_response(
        *,
        system_prompt: str,
        conversation_history,
        temperature: float,
        user_id,
        timeout: float,
        response_format,
        project_id=None,
        chapter_id=None,
        meter_metadata=None,
        flow=None,
    ):
        call_counter["count"] += 1
        content = conversation_history[0]["content"]
        return json.dumps([{"excerpt": content[:10]}])

    monkeypatch.setattr(extraction_service, "_fetch_prompt", fake_prompt)
    monkeypatch.setattr(extraction_service, "_with_isolated_llm", fake_llm_response)

    options = ExtractionOptions(custom_dimensions=["技能"])
    text = "第一章 測試內容\n第二章 測試內容"

    plan = await orchestrator.build_plan(text, options)
    assert plan.tasks, "應產生至少一個拆解任務"
    assert all(task.cached_chunks == 0 for task in plan.tasks)

    async def noop_progress(_update):
        return None

    result = await orchestrator.execute_plan(
        plan,
        text=text,
        user_id=None,
        progress_callback=noop_progress,
    )
    assert "characters" in result
    assert "custom" in result and "技能" in result["custom"]
    assert call_counter["count"] > 0

    first_run_calls = call_counter["count"]

    plan_after_cache = await orchestrator.build_plan(text, options)
    assert plan_after_cache.tasks
    assert all(task.cached_chunks == task.total_chunks for task in plan_after_cache.tasks)

    await orchestrator.execute_plan(
        plan_after_cache,
        text=text,
        user_id=None,
        progress_callback=noop_progress,
    )
    # 第二次執行應完全命中快取，不再增加 LLM 調用次數
    assert call_counter["count"] == first_run_calls


@pytest.mark.asyncio
async def test_preview_plan_summary(db_session, monkeypatch):
    repo = ResourceLibraryRepository(db_session)
    user = User(username="plan-user", hashed_password="pwd")
    db_session.add(user)
    await db_session.flush()

    record = await repo.create_novel_import(
        user_id=user.id,
        project_id=None,
        filename="demo.txt",
        file_size=20,
        file_format="txt",
        original_content="第一章 測試內容\n第二章 測試內容",
        extraction_status="pending",
        extraction_result=None,
    )
    await db_session.commit()

    service = NovelImportService(db_session)

    # 保證計畫預覽不會實際呼叫真實 LLM
    orchestrator = service.orchestrator
    extraction_service = orchestrator.extraction_service

    async def fake_prompt(prompt_name: str):
        return "固定提示"

    async def fake_llm_response(
        *,
        system_prompt: str,
        conversation_history,
        temperature: float,
        user_id,
        timeout: float,
        response_format,
        project_id=None,
        chapter_id=None,
        meter_metadata=None,
        flow=None,
    ):
        return json.dumps([{"excerpt": conversation_history[0]["content"][:5]}])

    monkeypatch.setattr(extraction_service, "_fetch_prompt", fake_prompt)
    monkeypatch.setattr(extraction_service, "_with_isolated_llm", fake_llm_response)

    preview = await service.preview_plan(
        import_id=record.id,
        user_id=user.id,
        options=ExtractionOptions(),
    )

    assert preview.import_id == record.id
    assert preview.chunk_count > 0
    assert preview.expected_requests >= preview.chunk_count
    assert preview.new_requests >= 0
    assert preview.tasks, "應至少有一個拆解任務"
