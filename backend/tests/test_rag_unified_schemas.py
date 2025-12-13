from __future__ import annotations

import pytest

from app.schemas.rag import RagMatchedTerm, RagScoreBreakdown
from app.schemas.rag_unified import RAGHitUnified, RAGScoreUnified, RAGSearchResponseUnified


def test_score_unified_accepts_breakdown() -> None:
    breakdown = RagScoreBreakdown(
        alpha=0.8,
        beta=0.2,
        raw_vector_score=0.42,
        raw_keyword_score=0.18,
        hybrid_score=0.5,
        matched_terms=[RagMatchedTerm(term="foo", positions=[1, 3])],
    )
    score = RAGScoreUnified(vector_score=0.4, keyword_score=0.2, hybrid_score=0.5, breakdown=breakdown)

    assert score.breakdown is not None
    assert score.breakdown.alpha == pytest.approx(0.8)
    assert score.breakdown.matched_terms and score.breakdown.matched_terms[0].term == "foo"


def test_hit_unified_preserves_legacy_fields() -> None:
    breakdown = RagScoreBreakdown(alpha=0.7, beta=0.3, hybrid_score=0.9)
    score = RAGScoreUnified(vector_score=0.6, keyword_score=0.4, hybrid_score=0.9, breakdown=breakdown)
    hit = RAGHitUnified(
        doc_id="doc-1",
        id="doc-1",
        document_id="doc-1",
        chunk_id="0",
        chunk_index=0,
        content="hello world",
        text="hello world",
        project_id="demo",
        novel_id="novel-1",
        scores=score,
        score=score.hybrid_score,
        hybrid_score=score.hybrid_score,
        vector_score=score.vector_score,
        keyword_score=score.keyword_score,
        score_breakdown=breakdown,
        matched_terms=[RagMatchedTerm(term="hello")],
        metadata={"category": "test", "tags": ["a"]},
    )

    assert hit.id == hit.doc_id == "doc-1"
    assert hit.text == hit.content
    assert hit.hybrid_score == pytest.approx(score.hybrid_score or 0.0)
    assert hit.score_breakdown is not None
    assert hit.matched_terms and hit.matched_terms[0].term == "hello"
    assert isinstance(hit.metadata, dict)


def test_search_response_unified_pagination_flags() -> None:
    hit = RAGHitUnified(doc_id="doc-a", content="text a", scores=RAGScoreUnified(hybrid_score=0.1))
    response = RAGSearchResponseUnified(
        hits=[hit],
        page=2,
        page_size=5,
        total=11,
        has_more=True,
        query="foo",
        debug={"backend": "sqlite"},
    )

    assert response.page == 2
    assert response.page_size == 5
    assert response.total == 11
    assert response.has_more is True
    assert response.hits[0].doc_id == "doc-a"
