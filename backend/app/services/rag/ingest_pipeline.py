from __future__ import annotations

import logging
import re
from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Sequence, Set
from uuid import uuid4

from ...core.config import settings
from ...schemas.rag import (
    ContentType,
    DocumentIngestionReport,
    IngestDocument,
    IngestionReport,
)
from .embedding_service import EmbeddingBatchResult, EmbeddingService
from ..vector_store_service import DEFAULT_PROJECT_ID
from .vector_store_service import RagStoredChunk, VectorStoreService

logger = logging.getLogger(__name__)


@dataclass
class ChunkCandidate:
    chunk_index: int
    text: str
    metadata: Dict[str, Any]
    chunk_hash: str


class IngestPipeline:
    """
    文檔 → 智能 chunk → hash 去重 → embedding cache → 批次寫入向量庫。
    """

    def __init__(
        self,
        *,
        embedding_service: Optional[EmbeddingService] = None,
        vector_store: Optional[VectorStoreService] = None,
        chunk_size: Optional[int] = None,
        chunk_overlap: Optional[int] = None,
    ) -> None:
        self.embedding_service = embedding_service or EmbeddingService()
        self.vector_store = vector_store or VectorStoreService()
        self.chunk_size = chunk_size or settings.vector_chunk_size
        self.chunk_overlap = chunk_overlap if chunk_overlap is not None else settings.vector_chunk_overlap

    async def ingest_documents(
        self,
        documents: Sequence[IngestDocument],
        *,
        project_id: Optional[str] = None,
        novel_id: Optional[str] = None,
    ) -> IngestionReport:
        reports: List[DocumentIngestionReport] = []
        total_chunks = 0
        total_embedded = 0
        total_from_cache = 0
        total_skipped = 0
        target_project = project_id or DEFAULT_PROJECT_ID
        target_novel = novel_id
        normalized_docs = [self._normalize_document(doc, target_project, target_novel) for doc in documents]

        for doc in normalized_docs:
            report = await self._ingest_single_document(doc)
            reports.append(report)
            total_chunks += report.num_chunks
            total_embedded += report.num_embedded
            total_from_cache += report.num_from_cache
            total_skipped += report.num_skipped_duplicate

        return IngestionReport(
            project_id=target_project,
            novel_id=target_novel,
            total_documents=len(documents),
            total_chunks=total_chunks,
            total_embedded=total_embedded,
            total_from_cache=total_from_cache,
            total_skipped_duplicate=total_skipped,
            documents=reports,
        )

    async def ingest_document(
        self,
        document: IngestDocument,
        *,
        project_id: Optional[str] = None,
        novel_id: Optional[str] = None,
    ) -> DocumentIngestionReport:
        normalized = self._normalize_document(
            document,
            project_id or document.project_id or DEFAULT_PROJECT_ID,
            novel_id or document.novel_id,
        )
        return await self._ingest_single_document(normalized)

    async def _ingest_single_document(self, document: IngestDocument) -> DocumentIngestionReport:
        report = DocumentIngestionReport(
            document_id=document.id,
            project_id=document.project_id or DEFAULT_PROJECT_ID,
            novel_id=document.novel_id,
        )
        content = (document.content or "").strip()
        if not content:
            report.errors.append("empty content")
            return report

        chunks = self._chunk_content(content, document.content_type)
        report.num_chunks = len(chunks)
        if not chunks:
            report.errors.append("no chunks generated")
            return report

        candidates, skipped_internal = self._prepare_candidates(document=document, chunks=chunks)
        report.num_skipped_duplicate += skipped_internal

        existing_hashes = await self.vector_store.find_existing_hashes([c.chunk_hash for c in candidates])
        filtered: List[ChunkCandidate] = [c for c in candidates if c.chunk_hash not in existing_hashes]
        report.num_skipped_duplicate += len(candidates) - len(filtered)

        if not filtered:
            return report

        try:
            embed_result = await self.embedding_service.embed_texts([c.text for c in filtered])
        except Exception as exc:  # pragma: no cover - 嵌入失敗時記錄錯誤
            logger.error("Embedding failed for document %s: %s", document.id, exc)
            report.errors.append(f"embedding failed: {exc}")
            return report

        report.num_from_cache = embed_result.from_cache
        report.num_embedded = max(len(filtered) - embed_result.from_cache, 0)

        stored_chunks = self._build_stored_chunks(document=document, chunks=filtered, embeddings=embed_result)
        written = await self.vector_store.upsert_chunks(stored_chunks)
        if written < len(stored_chunks):
            report.errors.append(f"vector store wrote {written}/{len(stored_chunks)} chunks")

        return report

    def _prepare_candidates(
        self,
        *,
        document: IngestDocument,
        chunks: Sequence[str],
    ) -> tuple[List[ChunkCandidate], int]:
        candidates: List[ChunkCandidate] = []
        seen_hashes: set[str] = set()
        skipped = 0
        for idx, chunk in enumerate(chunks):
            metadata = dict(document.metadata or {})
            metadata.setdefault("chunk_index", idx)
            metadata.setdefault("document_id", document.id)
            metadata.setdefault("project_id", document.project_id or DEFAULT_PROJECT_ID)
            if document.novel_id:
                metadata.setdefault("novel_id", document.novel_id)
            metadata = self._enrich_worldbook_metadata(metadata)
            chunk_hash = self.vector_store.compute_chunk_hash(chunk, metadata)
            if chunk_hash in seen_hashes:
                skipped += 1
                continue
            seen_hashes.add(chunk_hash)
            candidates.append(
                ChunkCandidate(
                    chunk_index=idx,
                    text=chunk,
                    metadata=metadata,
                    chunk_hash=chunk_hash,
                )
            )
        return candidates, skipped

    def _build_stored_chunks(
        self,
        *,
        document: IngestDocument,
        chunks: Sequence[ChunkCandidate],
        embeddings: EmbeddingBatchResult,
    ) -> List[RagStoredChunk]:
        stored: List[RagStoredChunk] = []
        project_value = document.project_id or document.metadata.get("project_id") or DEFAULT_PROJECT_ID
        novel_value = document.novel_id or document.metadata.get("novel_id")
        for idx, chunk in enumerate(chunks):
            embedding = embeddings.embeddings[idx] if idx < len(embeddings.embeddings) else []
            metadata = dict(chunk.metadata)
            metadata.setdefault("project_id", project_value)
            if novel_value:
                metadata.setdefault("novel_id", novel_value)
            metadata = self._enrich_worldbook_metadata(metadata)
            stored.append(
                RagStoredChunk(
                    id=uuid4().hex,
                    text=chunk.text,
                    embedding=embedding,
                    project_id=str(project_value) if project_value else DEFAULT_PROJECT_ID,
                    novel_id=str(novel_value) if novel_value is not None else None,
                    source=chunk.metadata.get("source") or document.id,
                    chunk_id=str(chunk.chunk_index),
                    metadata=metadata,
                    hash=chunk.chunk_hash,
                )
            )
        return stored

    def _normalize_document(
        self,
        document: IngestDocument,
        default_project_id: str,
        default_novel_id: Optional[str],
    ) -> IngestDocument:
        metadata = dict(document.metadata or {})
        target_project = document.project_id or metadata.get("project_id")
        normalized_project = target_project or default_project_id or DEFAULT_PROJECT_ID
        target_novel = document.novel_id or metadata.get("novel_id")
        normalized_novel = target_novel or default_novel_id
        metadata.setdefault("project_id", normalized_project)
        if normalized_novel:
            metadata.setdefault("novel_id", normalized_novel)
        metadata = self._enrich_worldbook_metadata(metadata)
        return IngestDocument(
            id=document.id,
            project_id=normalized_project,
            novel_id=normalized_novel,
            content=document.content,
            content_type=document.content_type,
            metadata=metadata,
        )

    def _chunk_content(self, content: str, content_type: ContentType) -> List[str]:
        if not content:
            return []
        if content_type == ContentType.MARKDOWN:
            return self._chunk_markdown(content)
        if content_type == ContentType.CODE:
            return self._chunk_code(content)
        return self._chunk_plain_text(content)

    def _chunk_plain_text(self, content: str) -> List[str]:
        blocks = [block.strip() for block in re.split(r"\n\s*\n+", content) if block.strip()]
        return self._chunk_segments(blocks, target=self.chunk_size)

    def _chunk_markdown(self, content: str) -> List[str]:
        # 以段落與標題區塊作為自然分段，稍微放寬單塊大小
        sections: List[str] = []
        current: List[str] = []
        for block in re.split(r"\n\s*\n+", content):
            trimmed = block.strip()
            if not trimmed:
                continue
            if trimmed.startswith("#"):
                if current:
                    sections.append("\n\n".join(current))
                    current = []
                sections.append(trimmed)
            else:
                current.append(trimmed)
        if current:
            sections.append("\n\n".join(current))
        target = int(self.chunk_size * 1.2)
        return self._chunk_segments(sections, target=target)

    def _chunk_code(self, content: str) -> List[str]:
        lines = [line.rstrip() for line in content.splitlines() if line.strip()]
        target = max(self.chunk_size // 2, 120)
        return self._chunk_segments(lines, target=target)

    def _chunk_segments(self, segments: Sequence[str], *, target: int) -> List[str]:
        if not segments:
            return []
        overlap = min(self.chunk_overlap, max(target // 2, 1))
        chunks: List[str] = []
        buffer = ""
        for segment in segments:
            segment = segment.strip()
            if not segment:
                continue
            if not buffer:
                buffer = segment
                continue
            if len(buffer) + 1 + len(segment) <= target:
                buffer = f"{buffer}\n{segment}"
            else:
                chunks.append(buffer.strip())
                tail = buffer[-overlap:] if overlap > 0 else ""
                buffer = f"{tail}\n{segment}" if tail else segment
        if buffer.strip():
            chunks.append(buffer.strip())
        return [c for c in chunks if c]

    def _enrich_worldbook_metadata(self, metadata: Dict[str, Any]) -> Dict[str, Any]:
        enriched = dict(metadata or {})
        context = enriched.get("worldbook_context") or {}
        entities = context.get("entities") or enriched.get("worldbook_entities") or []
        relation_graph = context.get("relation_graph") or enriched.get("worldbook_relations") or []
        template_tags = context.get("template_tags") or []

        worldbook_tags: Set[str] = set()
        entity_ids: Set[str] = set()
        involves: Dict[str, Set[str]] = {
            "characters": set(),
            "locations": set(),
            "factions": set(),
            "items": set(),
        }
        entity_signals: Dict[str, Any] = {}

        for tag in enriched.get("tags") or []:
            if tag:
                worldbook_tags.add(str(tag))
        for tag in template_tags or []:
            if tag:
                worldbook_tags.add(str(tag))

        def _normalize_entity_type(raw: str) -> str:
            lowered = raw.lower()
            if lowered.startswith("char"):
                return "characters"
            if lowered.startswith("loc"):
                return "locations"
            if lowered.startswith("faction"):
                return "factions"
            if lowered.startswith("item"):
                return "items"
            return ""

        for raw in entities:
            if not isinstance(raw, dict):
                continue
            ent_id = str(raw.get("id") or raw.get("entity_id") or raw.get("worldbook_id") or "").strip()
            ent_type = str(raw.get("entity_type") or raw.get("type") or "").strip()
            if ent_id:
                entity_ids.add(ent_id)
            type_key = _normalize_entity_type(ent_type) if ent_type else ""
            if type_key and ent_id:
                involves[type_key].add(ent_id)
            for tag in raw.get("tags") or []:
                if tag:
                    worldbook_tags.add(str(tag))
            signals = raw.get("ce_signals") or raw.get("signals")
            if ent_id and signals:
                entity_signals[ent_id] = signals

        normalized_relations: List[Dict[str, Any]] = []
        relation_types: Set[str] = set()
        for rel in relation_graph or []:
            if not isinstance(rel, dict):
                continue
            normalized = dict(rel)
            target_id = normalized.get("target_id") or normalized.get("target")
            if target_id is not None:
                normalized["target_id"] = str(target_id)
            source_id = normalized.get("source_id") or normalized.get("source")
            if source_id is not None:
                normalized["source_id"] = str(source_id)
            rel_type = normalized.get("relation_type") or normalized.get("type")
            if rel_type:
                normalized["relation_type"] = str(rel_type)
                relation_types.add(str(rel_type))
            normalized_relations.append(normalized)

        if worldbook_tags:
            enriched["worldbook_tags"] = sorted(worldbook_tags)
            enriched["tags"] = sorted(worldbook_tags)
        if entity_ids:
            enriched["worldbook_entity_ids"] = sorted(entity_ids)
        if normalized_relations:
            enriched["worldbook_relations"] = normalized_relations
        if relation_types:
            enriched["worldbook_relation_types"] = sorted(relation_types)
        if involves["characters"]:
            enriched["worldbook_involves_characters"] = sorted(involves["characters"])
        if involves["locations"]:
            enriched["worldbook_involves_locations"] = sorted(involves["locations"])
        if involves["factions"]:
            enriched["worldbook_involves_factions"] = sorted(involves["factions"])
        if involves["items"]:
            enriched["worldbook_involves_items"] = sorted(involves["items"])
        if entity_signals:
            enriched["worldbook_entity_signals"] = entity_signals
        if context.get("selection_reason") and "worldbook_selection_reason" not in enriched:
            enriched["worldbook_selection_reason"] = context.get("selection_reason")
        if context.get("source_refs") and "worldbook_source_refs" not in enriched:
            enriched["worldbook_source_refs"] = context.get("source_refs")
        if context.get("scope") and "worldbook_scope" not in enriched:
            enriched["worldbook_scope"] = context.get("scope")
        if context.get("hints") and "worldbook_hints_snapshot" not in enriched:
            enriched["worldbook_hints_snapshot"] = context.get("hints")
        return enriched


_shared_pipeline: Optional[IngestPipeline] = None


async def run_ingest_pipeline(
    documents: Sequence[IngestDocument],
    project_id: Optional[str] = DEFAULT_PROJECT_ID,
    novel_id: Optional[str] = None,
) -> IngestionReport:
    """
    便捷方法：共用 pipeline instance，並自動灌入 project_id。
    # NS-RAG-004-TEST
    """
    global _shared_pipeline
    if _shared_pipeline is None:
        _shared_pipeline = IngestPipeline()

    normalized: List[IngestDocument] = []
    for doc in documents:
        metadata = dict(doc.metadata or {})
        metadata.setdefault("project_id", project_id or DEFAULT_PROJECT_ID)
        if novel_id:
            metadata.setdefault("novel_id", novel_id)
        normalized.append(
            IngestDocument(
                id=doc.id,
                project_id=doc.project_id or project_id or DEFAULT_PROJECT_ID,
                novel_id=doc.novel_id or novel_id,
                content=doc.content,
                content_type=doc.content_type,
                metadata=metadata,
            )
        )
    return await _shared_pipeline.ingest_documents(
        normalized,
        project_id=project_id or DEFAULT_PROJECT_ID,
        novel_id=novel_id,
    )


__all__ = ["IngestPipeline", "run_ingest_pipeline"]
