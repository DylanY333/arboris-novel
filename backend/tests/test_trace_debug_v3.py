from __future__ import annotations

import pytest

from app.schemas.rag import RAGSearchRequest
from app.services.rag.rag_engine_service import RagEngineService
from app.services.vector_store_service import RagSearchHit as VectorSearchHit


class _DummyEmbeddingService:
    async def embed_text(self, text: str):
        return [0.0] if text else []


class _DummyVectorStore:
    def __init__(self, hits):
        self.hits = list(hits)
        self.calls = 0

    async def search_rag(self, **kwargs):
        self.calls += 1
        return list(self.hits), len(self.hits)


def _service_with_hits(hits):
    return RagEngineService(vector_store=_DummyVectorStore(hits), embedding_service=_DummyEmbeddingService())


@pytest.mark.anyio
async def test_trace_schema_complete():
    hits = [
        VectorSearchHit(
            document_id="doc-1",
            text="alpha",
            score=0.9,
            vector_score=0.8,
            keyword_score=0.3,
            metadata={"source": "unit"},
        ),
        VectorSearchHit(
            document_id="doc-2",
            text="beta",
            score=0.5,
            vector_score=0.4,
            keyword_score=0.2,
            metadata={"source": "unit"},
        ),
    ]
    service = _service_with_hits(hits)
    payload = RAGSearchRequest(query="alpha", top_k=2)

    response = await service.search(payload, debug=True)
    trace = response.debug.get("trace_v3") if response.debug else None

    assert trace is not None
    assert trace["query"] == "alpha"
    assert trace["filters"].get("project_id") is None
    assert trace["k"] == 2
    assert trace["vector_scores"]["doc-1"] == pytest.approx(0.8)
    assert trace["keyword_scores"]["doc-2"] == pytest.approx(0.2)
    assert trace["hybrid_scores"]["doc-1"] == pytest.approx(0.9)
    ranking = trace["ranking"]
    assert [item["doc_id"] for item in ranking] == ["doc-1", "doc-2"]
    assert ranking[0]["rank"] == 1


@pytest.mark.anyio
async def test_debug_hook_keeps_results_identical():
    hits = [
        VectorSearchHit(
            document_id="doc-stable",
            text="gamma",
            score=0.42,
            vector_score=0.33,
            keyword_score=0.22,
            metadata={},
        )
    ]
    service = _service_with_hits(hits)
    payload = RAGSearchRequest(query="gamma", top_k=1)

    normal = await service.search(payload, debug=False)
    with_trace = await service.search(payload, debug=True)

    assert [hit.doc_id for hit in normal.hits] == [hit.doc_id for hit in with_trace.hits]
    assert [hit.hybrid_score for hit in normal.hits] == [hit.hybrid_score for hit in with_trace.hits]
    assert normal.debug != with_trace.debug
    assert "trace_v3" in with_trace.debug


@pytest.mark.anyio
async def test_trace_deterministic():
    hits = [
        VectorSearchHit(
            document_id="doc-det",
            text="delta",
            score=0.73,
            vector_score=0.6,
            keyword_score=0.4,
            metadata={},
        )
    ]
    service = _service_with_hits(hits)
    payload = RAGSearchRequest(query="delta", top_k=1)

    first = await service.search(payload, debug=True)
    second = await service.search(payload, debug=True)

    assert first.debug["trace_v3"] == second.debug["trace_v3"]
