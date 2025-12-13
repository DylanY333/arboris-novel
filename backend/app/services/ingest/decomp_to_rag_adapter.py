from __future__ import annotations

from typing import Any, Dict, List, Optional

from ...schemas.rag import RAGChunk, RAGMetadata


def _extract_source_path(meta: Dict[str, Any], segment: Optional[Dict[str, Any]] = None) -> Optional[str]:
    """Derive a source path from known decomposition metadata without inventing new fields."""
    segment_meta = segment or {}
    return (
        segment_meta.get("source_path")
        or segment_meta.get("source_uri")
        or meta.get("source_path")
        or meta.get("source_uri")
        or meta.get("path")
    )


def adapt_decomposition_output(decomp_json: Dict[str, Any]) -> List[RAGChunk]:
    """
    Convert decomposition output (chapters/scenes/segments JSON) into RAG-ready chunks.
    Each segment maps to exactly one chunk while preserving ordering and lineage metadata.
    """
    segments = decomp_json.get("segments") or []
    meta = decomp_json.get("metadata") or {}
    novel_id = meta.get("novel_id")

    chunks: List[RAGChunk] = []
    for idx, segment in enumerate(segments):
        if not isinstance(segment, dict):
            continue

        source_path = _extract_source_path(meta, segment) or None
        chunk_id = segment.get("id") or segment.get("segment_id") or f"segment-{idx + 1}"
        chapter_id = segment.get("chapter_id")
        scene_id = segment.get("scene_id")
        text = segment.get("text") or ""

        lineage: Dict[str, Any] = {
            "chapter_id": chapter_id,
            "scene_id": scene_id,
            "segment_id": chunk_id,
        }
        for key in ("start_offset", "end_offset"):
            if key in segment:
                lineage[key] = segment.get(key)
        if source_path is not None:
            lineage["source_path"] = source_path
        raw_lineage = segment.get("lineage")
        if isinstance(raw_lineage, dict):
            for key, value in raw_lineage.items():
                if key not in lineage and value is not None:
                    lineage[key] = value

        metadata = RAGMetadata(
            source_path=source_path,
            extra={
                "chapter_id": chapter_id,
                "scene_id": scene_id,
                "segment_id": chunk_id,
                "lineage": lineage,
            },
        )

        chunks.append(
            RAGChunk(
                id=str(chunk_id),
                novel_id=novel_id,
                document_id=source_path,
                chunk_id=chunk_id,
                chunk_index=idx,
                text=text,
                metadata=metadata,
            )
        )

    return chunks


__all__ = ["adapt_decomposition_output"]
