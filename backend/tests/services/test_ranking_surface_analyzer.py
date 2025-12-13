from __future__ import annotations

import pytest

from app.schemas.ranking_surface_analyzer import SweepConfig
from app.services.rag.ranking_surface_analyzer import RankingSurfaceAnalyzer


def _sample_before_hits():
    return [
        {"doc_id": "d1", "vector_score": 0.8, "keyword_score": 0.2, "rank": 1},
        {"doc_id": "d2", "vector_score": 0.6, "keyword_score": 0.4, "rank": 2},
    ]


def _sample_after_hits():
    return [
        {"doc_id": "d1", "vector_score": 0.82, "keyword_score": 0.25, "rank": 2},
        {"doc_id": "d2", "vector_score": 0.58, "keyword_score": 0.45, "rank": 1},
        {"doc_id": "d3", "vector_score": 0.4, "keyword_score": 0.6, "rank": 3},
    ]


def test_analyzer_sampling_is_deterministic():
    analyzer = RankingSurfaceAnalyzer(
        vector_sweep=SweepConfig(param="angle_deg", start=0.0, end=0.4, step=0.2, unit="cosine"),
        keyword_sweep=SweepConfig(param="kw_weight", start=0.1, end=0.3, step=0.1, unit="weight"),
        alpha_values=[0.2, 0.8],
        beta_values=[0.8, 0.2],
        top_k=2,
    )

    result1 = analyzer.analyze("query text", before_hits=_sample_before_hits(), after_hits=_sample_after_hits(), query_id="q1")
    result2 = analyzer.analyze("query text", before_hits=_sample_before_hits(), after_hits=_sample_after_hits(), query_id="q1")

    assert result1.model_dump() == result2.model_dump()
    vector_surface = result1.surfaces.vector[0]
    assert [p.x for p in vector_surface.points] == pytest.approx([0.0, 0.2, 0.4])
    assert vector_surface.points[0].hit_ratio >= 0.0


def test_hybrid_grid_uses_alpha_beta_sweep():
    analyzer = RankingSurfaceAnalyzer(alpha_values=[0.0, 0.5, 1.0], beta_values=[0.0, 0.5, 1.0], top_k=2)
    analysis = analyzer.analyze("hybrid sweep", before_hits=_sample_before_hits(), after_hits=_sample_after_hits())

    grid = {(cell.alpha, cell.beta): cell for cell in analysis.surfaces.hybrid}
    target = grid[(0.5, 0.5)]
    doc_score = next(score for score in target.scores if score.doc_id == "d1")
    expected = 0.5 * 0.82 + 0.5 * 0.25
    assert doc_score.score == pytest.approx(expected, rel=1e-3)
    assert all(cell.hit_at_k is not None for cell in grid.values())
    assert analysis.aggregates.alpha_beta_optima


def test_ranking_trace_flags_movements_and_deltas():
    analyzer = RankingSurfaceAnalyzer(alpha_values=[0.5], beta_values=[0.5], top_k=2)
    before_hits = [
        {"doc_id": "a", "vector_score": 0.6, "keyword_score": 0.2, "rank": 3},
        {"doc_id": "b", "vector_score": 0.7, "keyword_score": 0.5, "rank": 1},
    ]
    after_hits = [
        {"doc_id": "a", "vector_score": 0.65, "keyword_score": 0.25, "rank": 1},
        {"doc_id": "c", "vector_score": 0.55, "keyword_score": 0.6, "rank": 2},
    ]

    analysis = analyzer.analyze("movement", before_hits=before_hits, after_hits=after_hits)
    trace = {item.doc_id: item for item in analysis.ranking_trace}

    assert trace["a"].movement.direction == "up"
    assert trace["a"].movement.delta_rank == 2  # 3 -> 1
    assert trace["a"].movement.delta_score is not None and trace["a"].movement.delta_score > 0

    assert trace["b"].movement.direction == "out"
    assert trace["c"].movement.direction == "new"

    assert analysis.aggregates.swap_count == len(analysis.ranking_trace)
    assert 0.0 <= analysis.aggregates.stability_index <= 1.0
