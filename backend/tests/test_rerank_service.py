from __future__ import annotations

from app.core.config import settings
from app.services.rerank_service import RerankService
from app.services.vector_store_service import RetrievedChunk


def _build_chunks() -> list[RetrievedChunk]:
    return [
        RetrievedChunk(content="內容 A", chapter_number=1, chapter_title="第一章", score=0.5, metadata={}),
        RetrievedChunk(content="內容 B", chapter_number=2, chapter_title="第二章", score=0.6, metadata={}),
    ]


def test_rerank_service_returns_original_when_disabled(monkeypatch):
    monkeypatch.setattr(settings, "rerank_provider", None, raising=False)
    service = RerankService()
    chunks = _build_chunks()

    result = asyncio_get_result(service.rerank_chunks("查詢", chunks))

    assert result == chunks


def test_rerank_service_with_stub_model(monkeypatch):
    monkeypatch.setattr(settings, "rerank_provider", None, raising=False)
    monkeypatch.setattr(settings, "rerank_model", "dummy-default", raising=False)

    class _StubReranker:
        def __init__(self, model_name: str, use_fp16: bool):
            self.model_name = model_name
            self.use_fp16 = use_fp16

        def compute_score(self, pairs, normalize=True):
            # 反向排序：第一個較低，第二個較高
            return [0.1, 0.9]

    monkeypatch.setattr("app.services.rerank_service.FlagReranker", _StubReranker, raising=False)

    service = RerankService(provider="local_bge", model="dummy-model")
    chunks = _build_chunks()

    result = asyncio_get_result(service.rerank_chunks("查詢", chunks))

    assert result[0].content == "內容 B"
    assert result[0].score == 0.9
    assert result[1].content == "內容 A"


def asyncio_get_result(awaitable):
    """帮助函数：在同步测试中运行异步协程。"""
    import asyncio

    return asyncio.run(awaitable)
