from __future__ import annotations

import json
from typing import Tuple

import pytest
import fastapi
from fastapi import FastAPI
from httpx import AsyncClient

# FastAPI < 0.110 不支持 APIRouter.response_model_exclude_none，兼容後續路由導入。
_orig_apirouter_init = fastapi.APIRouter.__init__


def _patched_apirouter_init(self, *args, **kwargs):
    kwargs.pop("response_model_exclude_none", None)
    return _orig_apirouter_init(self, *args, **kwargs)


fastapi.APIRouter.__init__ = _patched_apirouter_init

from app.api.routers import rag_engine
from app.schemas.user import UserInDB
from app.services.embedding_service import EmbeddingService
from app.services.vector_store_service import (
    DEFAULT_PROJECT_ID,
    RagStoredChunk,
    VectorStoreService,
)
from app.services.rag_engine_service import RagEngineService


@pytest.fixture
async def rag_test_client(monkeypatch, tmp_path) -> Tuple[AsyncClient, VectorStoreService]:
    vector_store = VectorStoreService(db_path=str(tmp_path / "rag_vectors.db"))
    # 確保路由使用測試專用的向量庫實例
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

    embedding_service = EmbeddingService()
    rag_service = RagEngineService(vector_store=vector_store, embedding_service=embedding_service)

    async def _service_override() -> RagEngineService:
        return rag_service

    app.dependency_overrides[rag_engine.get_current_user] = _user_override
    app.dependency_overrides[rag_engine.get_service] = _service_override

    async with AsyncClient(app=app, base_url="http://testserver") as client:
        yield client, vector_store


async def _insert_legacy_null_project_row(vector_store: VectorStoreService, *, embedding: list[float]) -> None:
    await vector_store.ensure_rag_schema()
    conn = vector_store.get_rag_conn_for_tests()
    conn.execute(
        """
        INSERT INTO rag_documents (
            id, project_id, novel_id, source, chunk_id, text, embedding, metadata_json, hash, created_at, updated_at
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, datetime('now'), datetime('now'))
        """,
        (
            "legacy-null",
            None,
            None,
            None,
            None,
            "legacy default partition",
            json.dumps(embedding),
            json.dumps({"legacy": True}),
            "legacy-null-hash",
        ),
    )
    conn.commit()


def _build_chunk(
    *,
    chunk_id: str,
    project_id: str | None,
    text: str,
    embedding: list[float],
    hash_value: str | None = None,
) -> RagStoredChunk:
    return RagStoredChunk(
        id=chunk_id,
        project_id=project_id,
        novel_id=None,
        source="test",
        chunk_id=chunk_id,
        text=text,
        embedding=embedding,
        metadata={"source": "test"},
        hash=hash_value,
    )


@pytest.mark.anyio
async def test_default_partition_includes_null_rows(rag_test_client) -> None:
    client, vector_store = rag_test_client
    embedder = EmbeddingService()
    query_text = "default partition query"
    embedding = await embedder.embed_text(query_text)

    await _insert_legacy_null_project_row(vector_store, embedding=embedding)
    await vector_store.upsert_rag_chunks(
        [
            _build_chunk(
                chunk_id="default-doc",
                project_id=None,
                text="default bucket row",
                embedding=embedding,
                hash_value="default-doc-hash",
            )
        ]
    )

    summary_resp = await client.get("/api/rag/index/summary", params={"project_id": DEFAULT_PROJECT_ID})
    assert summary_resp.status_code == 200
    summary = summary_resp.json()
    assert summary["total_rows"] == 2
    assert summary["by_project"][0]["rows"] == 2

    search_resp = await client.post(
        "/api/rag/search",
        json={"query": query_text, "project_id": None, "top_k": 5},
    )
    assert search_resp.status_code == 200
    hits = search_resp.json()["hits"]
    ids = {hit["id"] for hit in hits}
    assert {"legacy-null", "default-doc"} <= ids


@pytest.mark.anyio
async def test_search_isolation_between_projects(rag_test_client) -> None:
    client, vector_store = rag_test_client
    embedder = EmbeddingService()
    alpha_text = "alpha project content"
    beta_text = "beta project content"
    alpha_embedding = await embedder.embed_text(alpha_text)
    beta_embedding = await embedder.embed_text(beta_text)

    await vector_store.upsert_rag_chunks(
        [
            _build_chunk(
                chunk_id="alpha-doc",
                project_id="alpha",
                text=alpha_text,
                embedding=alpha_embedding,
                hash_value="alpha-hash",
            ),
            _build_chunk(
                chunk_id="beta-doc",
                project_id="beta",
                text=beta_text,
                embedding=beta_embedding,
                hash_value="beta-hash",
            ),
        ]
    )

    alpha_search = await client.post(
        "/api/rag/search",
        json={"query": alpha_text, "project_id": "alpha", "top_k": 3},
    )
    assert alpha_search.status_code == 200
    alpha_ids = {hit["id"] for hit in alpha_search.json()["hits"]}
    assert alpha_ids == {"alpha-doc"}

    beta_search = await client.post(
        "/api/rag/search",
        json={"query": beta_text, "project_id": "beta", "top_k": 3},
    )
    assert beta_search.status_code == 200
    beta_ids = {hit["id"] for hit in beta_search.json()["hits"]}
    assert beta_ids == {"beta-doc"}

    beta_health = await client.get("/api/rag/health", params={"project_id": "beta"})
    assert beta_health.status_code == 200
    assert beta_health.json()["vector_index_rows"] == 1


@pytest.mark.anyio
async def test_clear_rag_index_only_affects_target_project(rag_test_client) -> None:
    client, vector_store = rag_test_client
    embedder = EmbeddingService()
    alpha_text = "alpha should be cleared"
    beta_text = "beta should remain"
    alpha_embedding = await embedder.embed_text(alpha_text)
    beta_embedding = await embedder.embed_text(beta_text)

    await vector_store.upsert_rag_chunks(
        [
            _build_chunk(
                chunk_id=f"alpha-doc-{idx}",
                project_id="alpha",
                text=f"{alpha_text} #{idx}",
                embedding=alpha_embedding,
                hash_value=f"alpha-hash-{idx}",
            )
            for idx in range(2)
        ]
        + [
            _build_chunk(
                chunk_id="beta-doc",
                project_id="beta",
                text=beta_text,
                embedding=beta_embedding,
                hash_value="beta-hash",
            )
        ]
    )

    clear_resp = await client.post("/api/rag/index/clear", json={"project_id": "alpha"})
    assert clear_resp.status_code == 200
    assert clear_resp.json()["cleared_rows"] == 2

    alpha_health = await client.get("/api/rag/health", params={"project_id": "alpha"})
    assert alpha_health.status_code == 200
    assert alpha_health.json()["vector_index_rows"] == 0

    beta_health = await client.get("/api/rag/health", params={"project_id": "beta"})
    assert beta_health.status_code == 200
    assert beta_health.json()["vector_index_rows"] == 1

    beta_search = await client.post(
        "/api/rag/search",
        json={"query": beta_text, "project_id": "beta", "top_k": 3},
    )
    assert beta_search.status_code == 200
    beta_hits = beta_search.json()["hits"]
    assert beta_hits and beta_hits[0]["id"] == "beta-doc"

    alpha_search = await client.post(
        "/api/rag/search",
        json={"query": alpha_text, "project_id": "alpha", "top_k": 3},
    )
    assert alpha_search.status_code == 200
    assert alpha_search.json()["hits"] == []
