from __future__ import annotations

from typing import Dict, Iterable, List, Optional, Sequence, Set

import pytest

from app.schemas.rag import ContentType, IngestDocument
from app.services.rag.embedding_service import EmbeddingBatchResult
from app.services.rag.ingest_pipeline import IngestPipeline
from app.services.rag.vector_store_service import RagStoredChunk


class FakeEmbeddingService:
    """Deterministic embedder with in-memory cache for tests."""

    def __init__(self) -> None:
        self._cache: Dict[str, List[float]] = {}
        self.calls = 0

    async def embed_texts(self, texts: Sequence[str]) -> EmbeddingBatchResult:
        embeddings: List[List[float]] = []
        from_cache = 0
        for text in texts:
            key = text or ""
            if key in self._cache:
                from_cache += 1
                embeddings.append(self._cache[key])
                continue
            self.calls += 1
            vector = self._vectorize(key)
            self._cache[key] = vector
            embeddings.append(vector)
        return EmbeddingBatchResult(embeddings=embeddings, from_cache=from_cache)

    def _vectorize(self, text: str) -> List[float]:
        return [float((idx + 1) % 7) for idx, _ in enumerate(text[:8])]


class FakeVectorStore:
    """In-memory vector store to observe dedup and writes."""

    def __init__(self) -> None:
        self.saved: List[RagStoredChunk] = []
        self.existing_hashes: Set[str] = set()

    def compute_chunk_hash(self, text: str, metadata: Optional[Dict[str, object]]) -> str:
        from app.services.vector_store_service import VectorStoreService as _LegacyVS

        return _LegacyVS._compute_chunk_hash(text, metadata)

    async def find_existing_hashes(self, hashes: Sequence[str]) -> Set[str]:
        return {h for h in hashes if h in self.existing_hashes}

    async def upsert_chunks(self, chunks: Iterable[RagStoredChunk]) -> int:
        items = list(chunks)
        self.saved.extend(items)
        for item in items:
            if item.hash:
                self.existing_hashes.add(item.hash)
        return len(items)


@pytest.mark.asyncio
async def test_chunking_across_content_types() -> None:
    pipeline = IngestPipeline(
        embedding_service=FakeEmbeddingService(),
        vector_store=FakeVectorStore(),
        chunk_size=32,
        chunk_overlap=0,
    )

    text_chunks = pipeline._chunk_content("A\n\n\nB", ContentType.TEXT)
    md_chunks = pipeline._chunk_content("# Title\n\ncontent\n\n## Sub\n\nmore", ContentType.MARKDOWN)
    code_chunks = pipeline._chunk_content("line1\n\n\nline2\nline3", ContentType.CODE)

    assert text_chunks and all(chunk.strip() for chunk in text_chunks)
    assert md_chunks and all(chunk.strip() for chunk in md_chunks)
    assert code_chunks and all(chunk.strip() for chunk in code_chunks)


@pytest.mark.asyncio
async def test_dedup_within_single_document() -> None:
    store = FakeVectorStore()
    pipeline = IngestPipeline(
        embedding_service=FakeEmbeddingService(),
        vector_store=store,
        chunk_size=8,
        chunk_overlap=0,
    )
    doc = IngestDocument(content="Line A\n\nLine A\n\nLine B", content_type=ContentType.TEXT)

    report = await pipeline.ingest_document(doc)

    # SSOT (observed behavior): duplicate chunks come from the embedding cache
    assert report.num_from_cache > 0
    assert report.num_skipped_duplicate == 0
    assert report.num_chunks >= report.num_embedded + report.num_skipped_duplicate
    assert len(store.saved) == report.num_chunks


@pytest.mark.asyncio
async def test_global_hash_dedup_across_documents() -> None:
    store = FakeVectorStore()
    pipeline = IngestPipeline(
        embedding_service=FakeEmbeddingService(),
        vector_store=store,
        chunk_size=8,
        chunk_overlap=0,
    )
    doc1 = IngestDocument(content="Repeat me", content_type=ContentType.TEXT)
    doc2 = IngestDocument(content="Repeat me", content_type=ContentType.TEXT)

    report1 = await pipeline.ingest_document(doc1)
    report2 = await pipeline.ingest_document(doc2)

    assert report1.num_embedded > 0
    assert report2.num_embedded == 0
    assert report2.num_skipped_duplicate >= 1
    assert len(store.saved) == 1


@pytest.mark.asyncio
async def test_embedding_cache_hits_reported() -> None:
    embedder = FakeEmbeddingService()
    pipeline = IngestPipeline(
        embedding_service=embedder,
        vector_store=FakeVectorStore(),
        chunk_size=32,
        chunk_overlap=0,
    )
    doc1 = IngestDocument(id="doc1", content="Cache me", content_type=ContentType.TEXT)
    doc2 = IngestDocument(id="doc2", content="Cache me", content_type=ContentType.TEXT)

    report1 = await pipeline.ingest_document(doc1)
    report2 = await pipeline.ingest_document(doc2)

    assert report1.num_from_cache == 0
    assert report2.num_from_cache >= 1
    assert embedder.calls >= 1


@pytest.mark.asyncio
async def test_ingestion_report_totals_match_documents() -> None:
    pipeline = IngestPipeline(
        embedding_service=FakeEmbeddingService(),
        vector_store=FakeVectorStore(),
        chunk_size=16,
        chunk_overlap=0,
    )
    docs = [
        IngestDocument(id="d1", content="One", content_type=ContentType.TEXT),
        IngestDocument(id="d2", content="Two", content_type=ContentType.TEXT),
    ]

    report = await pipeline.ingest_documents(docs)
    assert report.total_documents == 2
    assert report.total_chunks == sum(doc_report.num_chunks for doc_report in report.documents)
    assert report.total_embedded == sum(doc_report.num_embedded for doc_report in report.documents)
    assert report.total_from_cache == sum(doc_report.num_from_cache for doc_report in report.documents)
    assert report.total_skipped_duplicate == sum(doc_report.num_skipped_duplicate for doc_report in report.documents)
