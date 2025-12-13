from __future__ import annotations

import pytest

from app.schemas.rag import ContentType, IngestDocument, RAGMetadata, RAGSearchRequest, WorldbookFilters, WorldbookHints
from app.services.embedding_service import EmbeddingService
from app.services.ingest_pipeline import IngestPipeline
from app.services.rag.embedding_service import EmbeddingService as RagEmbeddingService
from app.services.rag.ingest_pipeline import IngestPipeline as RagIngestPipeline
from app.services.rag.vector_store_service import VectorStoreService as RagVectorStoreService
from app.services.rag_engine_service import RagEngineService
from app.services.vector_store_service import RagStoredChunk, VectorStoreService


@pytest.mark.anyio
async def test_rag_ingest_and_search(tmp_path) -> None:
    db_path = tmp_path / "rag_vectors.db"
    vector_store = VectorStoreService(db_path=str(db_path))
    embedding = EmbeddingService()
    ingest = IngestPipeline(embedding_service=embedding, vector_store=vector_store)
    rag_engine = RagEngineService(embedding_service=embedding, vector_store=vector_store)

    text_a = "靈根 飛升 修仙 世界觀：凡人追求長生，靠靈根覺醒踏入仙途。"
    text_b = "都市 打工 996 裁員 現代故事：主角在大廠經歷裁員風暴。"

    await ingest.ingest_text(text=text_a, project_id="demo", source="case_a")
    await ingest.ingest_text(text=text_b, project_id="demo", source="case_b")

    result_a = await rag_engine.search(RAGSearchRequest(query="靈根 飛升", project_id="demo", top_k=2))
    assert result_a.hits, "expected hits for 修仙查詢"
    assert "靈根" in result_a.hits[0].text

    result_b = await rag_engine.search(RAGSearchRequest(query="996 裁員", project_id="demo", top_k=2))
    assert result_b.hits, "expected hits for 都市打工查詢"
    assert "996" in result_b.hits[0].text


@pytest.mark.anyio
async def test_rag_ingest_injects_worldbook_metadata(tmp_path) -> None:
    db_path = tmp_path / "rag_vectors.db"
    vector_store = VectorStoreService(db_path=str(db_path))
    embedding = RagEmbeddingService()
    rag_store = RagVectorStoreService(backend=vector_store)
    ingest = RagIngestPipeline(
        embedding_service=embedding,
        vector_store=rag_store,
        chunk_size=128,
        chunk_overlap=0,
    )

    worldbook_context = {
        "entities": [
            {"id": "char-1", "entity_type": "character", "tags": ["role:mentor"], "ce_signals": {"hook": "duty"}},
            {"id": "loc-1", "entity_type": "location", "tags": ["locale:desert"]},
        ],
        "relation_graph": [{"source_id": "char-1", "target_id": "loc-1", "relation_type": "located-in"}],
        "template_tags": ["faction:rebels"],
        "selection_reason": "unit-test",
    }

    await ingest.ingest_document(
        IngestDocument(
            content="A mentor meets a hero in the desert.",
            content_type=ContentType.TEXT,
            metadata={"worldbook_context": worldbook_context},
        ),
        project_id="demo",
    )

    conn = vector_store.get_rag_conn_for_tests()
    row = conn.execute("SELECT metadata_json FROM rag_documents LIMIT 1").fetchone()
    assert row, "metadata should be written"
    metadata = vector_store._deserialize_metadata(row["metadata_json"])  # noqa: SLF001 - test helper reuse
    assert set(metadata.get("worldbook_entity_ids") or []) == {"char-1", "loc-1"}
    assert "role:mentor" in metadata.get("tags", [])
    assert "locale:desert" in metadata.get("tags", [])
    assert metadata.get("worldbook_relation_types") == ["located-in"]
    assert metadata.get("worldbook_involves_characters") == ["char-1"]
    assert metadata.get("worldbook_involves_locations") == ["loc-1"]
    assert metadata.get("worldbook_entity_signals", {}).get("char-1") == {"hook": "duty"}


@pytest.mark.anyio
async def test_worldbook_filters_and_hints_do_not_change_scores(tmp_path) -> None:
    db_path = tmp_path / "rag_vectors.db"
    vector_store = VectorStoreService(db_path=str(db_path))
    embedding = EmbeddingService()
    rag_engine = RagEngineService(embedding_service=embedding, vector_store=vector_store)

    text = "Shared scene beat for tie-breaking."
    embeddings = await embedding.embed_texts([text, text])
    chunks = [
        RagStoredChunk(
            id="doc-a",
            project_id="demo",
            source="test",
            chunk_id="0",
            text=text,
            embedding=embeddings[0],
            metadata={
                "worldbook_entity_ids": ["char-1"],
                "worldbook_involves_characters": ["char-1"],
                "tags": ["role:mentor"],
            },
            hash=None,
        ),
        RagStoredChunk(
            id="doc-b",
            project_id="demo",
            source="test",
            chunk_id="1",
            text=text,
            embedding=embeddings[1],
            metadata={
                "worldbook_entity_ids": ["char-2"],
                "worldbook_involves_characters": ["char-2"],
                "tags": ["role:antagonist"],
            },
            hash=None,
        ),
    ]
    await vector_store.upsert_rag_chunks(chunks)

    filtered = await rag_engine.search(
        RAGSearchRequest(
            query="scene beat",
            project_id="demo",
            top_k=2,
            worldbook_filters=WorldbookFilters(character_ids=["char-1"]),
        )
    )
    assert filtered.hits and all(
        isinstance(hit.metadata, RAGMetadata) and "char-1" in (hit.metadata.entity_ids or []) for hit in filtered.hits
    )

    hinted = await rag_engine.search(
        RAGSearchRequest(
            query="scene beat",
            project_id="demo",
            top_k=2,
            worldbook_hints=WorldbookHints(character_ids=["char-2"]),
        )
    )
    assert hinted.hits and isinstance(hinted.hits[0].metadata, RAGMetadata)
    assert "char-2" in (hinted.hits[0].metadata.entity_ids or [])
    assert hinted.hits[0].scores.hybrid_score == hinted.hits[1].scores.hybrid_score
