from __future__ import annotations

import asyncio

import pytest
from httpx import AsyncClient


def test_rag_ingest_minimal_flow(api_test_app):
    app = api_test_app["app"]
    vector_store = api_test_app["vector_store"]
    payload = [
        {
            "id": "doc-001",
            "content": "In the beginning, there was only mist.\n\nA hero steps forward.",
            "metadata": {"source": "unit-test"},
        }
    ]

    async def _run():
        async with AsyncClient(app=app, base_url="http://testserver") as client:
            response = await client.post("/api/rag/ingest", json=payload)
        return response

    response = asyncio.run(_run())
    assert response.status_code == 200
    body = response.json()

    assert body["success"] is True
    assert body["total_documents"] == 1
    assert body["total_chunks"] >= 1
    assert body["documents"][0]["errors"] == []

    # Verify that chunks were actually persisted into the test vector store.
    conn = vector_store.get_rag_conn_for_tests()
    row = conn.execute("SELECT COUNT(*) FROM rag_documents").fetchone()
    assert row is not None
    assert row[0] >= 1
