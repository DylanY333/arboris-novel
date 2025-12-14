from __future__ import annotations

import fastapi
import pytest
from fastapi import FastAPI
from httpx import ASGITransport, AsyncClient

# FastAPI < 0.110 不支持 APIRouter.response_model_exclude_none，沿用既有測試補丁。
_orig_apirouter_init = fastapi.APIRouter.__init__


def _patched_apirouter_init(self, *args, **kwargs):
    kwargs.pop("response_model_exclude_none", None)
    return _orig_apirouter_init(self, *args, **kwargs)


fastapi.APIRouter.__init__ = _patched_apirouter_init

from app.api.routers import rag_engine
from app.schemas.user import UserInDB
from app.services.rag_engine_service import RagEngineService
from app.services.vector_store_service import RagSearchHit as VectorSearchHit


class DummyEmbeddingService:
    async def embed_text(self, text: str):
        # 回傳固定向量即可，不影響 search_debug 的格式化流程。
        return [0.1 for _ in text.split()] or [0.1]


class DummyVectorStore:
    def __init__(self) -> None:
        self.next_hits: list[VectorSearchHit] = []
        self.search_calls: list[dict] = []

    async def search_rag(self, **kwargs):
        self.search_calls.append(kwargs)
        return list(self.next_hits)


@pytest.fixture
def rag_debug_client(event_loop, monkeypatch) -> tuple[AsyncClient, DummyVectorStore, RagEngineService]:
    vector_store = DummyVectorStore()
    embedding_service = DummyEmbeddingService()
    monkeypatch.setattr(rag_engine, "_shared_vector_store", vector_store)

    app = FastAPI()
    app.include_router(rag_engine.router)

    dummy_user = UserInDB(
        id=1,
        username="tester",
        email="tester@example.com",
        is_admin=True,
        must_change_password=False,
        hashed_password="secret",
    )

    async def _user_override() -> UserInDB:
        return dummy_user

    rag_service = RagEngineService(vector_store=vector_store, embedding_service=embedding_service)

    async def _service_override() -> RagEngineService:
        return rag_service

    app.dependency_overrides[rag_engine.get_current_user] = _user_override
    app.dependency_overrides[rag_engine.get_service] = _service_override

    transport = ASGITransport(app=app)
    client = AsyncClient(transport=transport, base_url="http://testserver")
    try:
        yield client, vector_store, rag_service
    finally:
        event_loop.run_until_complete(client.aclose())


def test_search_debug_empty_query_returns_empty_hits(event_loop, rag_debug_client) -> None:
    client, vector_store, _ = rag_debug_client

    resp = event_loop.run_until_complete(
        client.post("/api/rag/search/debug", json={"query": "   ", "top_k": 5})
    )
    assert resp.status_code == 200
    data = resp.json()

    assert data["hits"] == []
    debug = data["debug"]
    assert debug["hit_count"] == 0
    assert isinstance(debug["alpha"], (int, float))
    assert isinstance(debug["beta"], (int, float))
    assert debug.get("query_terms") in (None, [])
    # 空查詢不會觸發向量檢索。
    assert not vector_store.search_calls


def test_search_debug_single_hit_breakdown(event_loop, rag_debug_client) -> None:
    client, vector_store, service = rag_debug_client
    vector_store.next_hits = [
        VectorSearchHit(
            document_id="doc-1",
            project_id="default",
            novel_id=None,
            chunk_id="0",
            text="修仙者在仙門內修煉靈根",
            score=0.9,
            vector_score=0.8,
            keyword_score=0.7,
            metadata={"foo": "bar"},
        )
    ]

    resp = event_loop.run_until_complete(
        client.post(
            "/api/rag/search/debug",
            json={"query": "修仙 靈根", "project_id": "default", "top_k": 3},
        )
    )
    assert resp.status_code == 200
    body = resp.json()
    hits = body["hits"]
    assert len(hits) == 1
    hit = hits[0]

    assert hit["doc_id"] == "doc-1"
    assert hit["chunk_index"] in (0, None)
    assert hit["vector_score"] == pytest.approx(0.8)
    assert hit["keyword_score"] == pytest.approx(0.7)
    assert hit["hybrid_score"] == pytest.approx(0.9)
    breakdown = hit["score_breakdown"]
    assert breakdown["alpha"] == pytest.approx(service.hybrid_alpha)
    assert breakdown["beta"] == pytest.approx(service.hybrid_beta)
    assert breakdown["raw_vector_score"] == pytest.approx(0.8)
    assert breakdown["raw_keyword_score"] == pytest.approx(0.7)
    assert breakdown["hybrid_score"] == pytest.approx(0.9)


def test_search_debug_matched_terms_positions(event_loop, rag_debug_client) -> None:
    client, vector_store, _ = rag_debug_client
    vector_store.next_hits = [
        VectorSearchHit(
            document_id="doc-terms",
            project_id="default",
            novel_id=None,
            chunk_id="0",
            text="abcd 修仙 abcd 修仙",
            score=0.5,
            vector_score=0.4,
            keyword_score=0.3,
            metadata={},
        )
    ]

    resp = event_loop.run_until_complete(
        client.post(
            "/api/rag/search/debug",
            json={"query": "修仙", "project_id": "default", "top_k": 2},
        )
    )
    assert resp.status_code == 200
    hit = resp.json()["hits"][0]

    matched = hit["matched_terms"]
    assert isinstance(matched, list) and matched
    assert matched[0]["term"] == "修仙"
    positions = matched[0]["positions"]
    assert isinstance(positions, list) and len(positions) >= 1
    assert positions == sorted(positions)

    breakdown_terms = hit["score_breakdown"]["matched_terms"]
    assert breakdown_terms and breakdown_terms[0]["term"] == "修仙"
