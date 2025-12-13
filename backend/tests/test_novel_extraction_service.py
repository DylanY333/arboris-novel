from __future__ import annotations

import json

import pytest

from app.services.novel_extraction_service import NovelExtractionService


@pytest.mark.asyncio
async def test_chunk_text_splits_long_input(db_session):
    service = NovelExtractionService(db_session)
    service._max_chunk_chars = 50
    service._chunk_overlap = 10
    text = "\n\n".join([f"段落{i}" * 20 for i in range(3)])
    chunks = service._chunk_text_by_length(text, service._max_chunk_chars, service._chunk_overlap)
    assert len(chunks) > 1
    assert all(len(chunk) <= service._max_chunk_chars for chunk in chunks)


def test_merge_results_list_deduplicate(db_session):
    service = NovelExtractionService(db_session)
    first = [{"name": "A"}]
    second = [{"name": "A"}, {"name": "B"}]
    merged = service._merge_results(first, second)
    assert merged == [{"name": "A"}, {"name": "B"}]


def test_merge_results_dict_prefers_longer(db_session):
    service = NovelExtractionService(db_session)
    first = {"intro": "短"}
    second = {"intro": "比較長的描述"}
    merged = service._merge_results(first, second)
    assert merged["intro"] == "比較長的描述"


@pytest.mark.asyncio
async def test_extract_uses_cache(db_session, monkeypatch):
    service = NovelExtractionService(db_session)

    async def fake_prompt(prompt_name):
        return "提示詞"

    call_count = {"value": 0}

    async def fake_llm_response(**kwargs):
        call_count["value"] += 1
        return json.dumps([{ "name": "角色", "source": kwargs["conversation_history"][0]["content"][:5]}])

    monkeypatch.setattr(service.prompt_service, "get_prompt", fake_prompt)
    monkeypatch.setattr(service.llm_service, "get_llm_response", fake_llm_response)

    result1 = await service.extract_characters("第一章 測試內容", user_id=None)
    assert call_count["value"] == 1
    assert isinstance(result1, list) and result1

    result2 = await service.extract_characters("第一章 測試內容", user_id=None)
    assert call_count["value"] == 1  # 第二次應該命中快取
    assert result2 == result1
