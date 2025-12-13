from __future__ import annotations

import asyncio

from httpx import AsyncClient


def test_rag_search_returns_hit(api_test_app):
    app = api_test_app["app"]

    async def _run_search():
        async with AsyncClient(app=app, base_url="http://testserver") as client:
            ingest_payload = [
                {
                    "id": "doc-search",
                    "content": "The hero awakens in a quiet village and begins the journey.",
                    "metadata": {"source": "unit-test"},
                }
            ]
            ingest_resp = await client.post("/api/rag/ingest", json=ingest_payload)
            assert ingest_resp.status_code == 200
            assert ingest_resp.json()["total_chunks"] >= 1

            return await client.post(
                "/api/rag/search",
                json={"query": "hero journey", "project_id": "default", "top_k": 5},
            )

    search_resp = asyncio.run(_run_search())
    assert search_resp.status_code == 200
    data = search_resp.json()

    assert data["hits"]
    top_hit = data["hits"][0]

    assert "hero" in (top_hit.get("text") or top_hit.get("content") or "").lower()
    assert isinstance(top_hit.get("hybrid_score"), (int, float))
    assert top_hit.get("metadata", {}).get("extra", {}).get("document_id") == "doc-search"
    assert data.get("debug", {}).get("hit_count", 0) >= 1
