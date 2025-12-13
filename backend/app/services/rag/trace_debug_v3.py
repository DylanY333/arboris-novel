from __future__ import annotations

from typing import Any, Dict, List, Optional


TraceV3 = Dict[str, Any]


class TraceBuilderV3:
    """
    Deterministic trace collector for RAG search.
    Records query context and per-document scores without mutating external state.
    """

    def __init__(self) -> None:
        self._query_text: Optional[str] = None
        self._filters: Dict[str, Any] = {}
        self._k: Optional[int] = None
        self._vector_scores: Dict[str, Optional[float]] = {}
        self._keyword_scores: Dict[str, Optional[float]] = {}
        self._hybrid_scores: Dict[str, Optional[float]] = {}
        self._ranking_order: List[str] = []

    def record_query(self, query_text: str, filters: Optional[Dict[str, Any]], k: Optional[int]) -> None:
        self._query_text = query_text
        self._filters = dict(filters or {})
        self._k = k

    def record_vector_scores(self, doc_id_to_vector_score: Dict[Any, Any]) -> None:
        self._vector_scores = self._normalize_scores(doc_id_to_vector_score)

    def record_keyword_scores(self, doc_id_to_keyword_score: Dict[Any, Any]) -> None:
        self._keyword_scores = self._normalize_scores(doc_id_to_keyword_score)

    def compute_hybrid_trace(self, doc_id_to_hybrid_score: Dict[Any, Any]) -> None:
        normalized = self._normalize_scores(doc_id_to_hybrid_score)
        self._hybrid_scores = normalized
        self._ranking_order = list(normalized.keys())

    def produce_trace(self) -> TraceV3:
        doc_ids = self._ranking_order or self._stable_doc_ids()
        ranking = [
            {
                "doc_id": doc_id,
                "rank": idx + 1,
                "vector_score": self._vector_scores.get(doc_id),
                "keyword_score": self._keyword_scores.get(doc_id),
                "hybrid_score": self._hybrid_scores.get(doc_id),
            }
            for idx, doc_id in enumerate(doc_ids)
        ]
        return {
            "query": self._query_text,
            "filters": self._filters,
            "k": self._k,
            "vector_scores": {doc_id: self._vector_scores.get(doc_id) for doc_id in doc_ids},
            "keyword_scores": {doc_id: self._keyword_scores.get(doc_id) for doc_id in doc_ids},
            "hybrid_scores": {doc_id: self._hybrid_scores.get(doc_id) for doc_id in doc_ids},
            "ranking": ranking,
        }

    def _normalize_scores(self, raw: Dict[Any, Any]) -> Dict[str, Optional[float]]:
        normalized: Dict[str, Optional[float]] = {}
        for doc_id, score in raw.items():
            if doc_id is None:
                continue
            normalized[str(doc_id)] = float(score) if score is not None else None
        return normalized

    def _stable_doc_ids(self) -> List[str]:
        seen: set[str] = set()
        ordered: List[str] = []
        for source in (self._hybrid_scores, self._vector_scores, self._keyword_scores):
            for doc_id in source.keys():
                if doc_id not in seen:
                    seen.add(doc_id)
                    ordered.append(doc_id)
        return ordered


__all__ = ["TraceBuilderV3", "TraceV3"]
