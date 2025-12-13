import pytest

from app.services.chapter_context_service import ChapterContextService


class DummyLLM:
    async def get_embedding(self, *args, **kwargs):
        return [0.0]


@pytest.mark.asyncio
async def test_build_context_packet_without_vector_store():
    service = ChapterContextService(llm_service=DummyLLM(), vector_store=None)
    packet = await service.build_context_packet(project_id="p1", query_text="  測試 查詢 ", user_id=1)
    assert packet["query"] == "測試 查詢"
    assert packet["chunks"] == []
    assert packet["summaries"] == []
