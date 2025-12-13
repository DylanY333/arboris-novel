from __future__ import annotations

from typing import Any, Dict, Iterable, List, Mapping, Optional, Sequence, Tuple

from ...schemas.ranking_surface_analyzer import (
    AlphaBetaOptimum,
    HybridDocScore,
    HybridSurfaceCell,
    KeywordSurface,
    MovementDelta,
    RankingAggregates,
    RankingDocScore,
    RankingMovement,
    RankingSurfaceAnalysis,
    RankingSurfaces,
    ScoreSnapshot,
    SurfacePoint,
    SweepConfig,
    VectorSurface,
)
from ..vector_store_service import DEFAULT_HYBRID_ALPHA, DEFAULT_HYBRID_BETA


class RankingSurfaceAnalyzer:
    """Ranking Surface Analyzer v1 (NS-RAG-012-C) for Debug/Explainability."""

    def __init__(
        self,
        *,
        vector_sweep: Optional[SweepConfig] = None,
        keyword_sweep: Optional[SweepConfig] = None,
        alpha_values: Optional[Sequence[float]] = None,
        beta_values: Optional[Sequence[float]] = None,
        base_alpha: float = DEFAULT_HYBRID_ALPHA,
        base_beta: Optional[float] = None,
        top_k: int = 5,
    ) -> None:
        self.vector_sweep = vector_sweep or SweepConfig(param="angle_deg", start=0.0, end=1.0, step=0.2, unit="cosine")
        self.keyword_sweep = keyword_sweep or SweepConfig(param="kw_weight", start=0.0, end=1.0, step=0.25, unit="weight")
        self.alpha_values = self._unique_sorted(alpha_values or [0.0, 0.25, 0.5, 0.75, 1.0])
        self.beta_values = self._unique_sorted(beta_values or [0.0, 0.25, 0.5, 0.75, 1.0])
        self.base_alpha = base_alpha
        self.base_beta = DEFAULT_HYBRID_BETA if base_beta is None else base_beta
        self.top_k = max(1, int(top_k or 1))

    def analyze(
        self,
        query_text: str,
        *,
        before_hits: Sequence[Mapping[str, Any] | RankingDocScore],
        after_hits: Sequence[Mapping[str, Any] | RankingDocScore],
        query_id: Optional[str] = None,
        stage: str = "after",
    ) -> RankingSurfaceAnalysis:
        before_norm = self._normalize_hits(before_hits)
        after_norm = self._normalize_hits(after_hits)
        doc_pool = self._merge_docs(before_norm, after_norm)
        baseline_top = self._top_doc_ids(after_norm)

        vector_surface = self._build_vector_surface(doc_pool)
        keyword_surface = self._build_keyword_surface(doc_pool)
        hybrid_surface = self._build_hybrid_surface(doc_pool, baseline_top)
        trace = self._build_trace(before_norm, after_norm)
        aggregates = self._compute_aggregates(trace, hybrid_surface)

        sweep_config = {
            "vector": self._sweep_values(self.vector_sweep),
            "keyword": self._sweep_values(self.keyword_sweep),
            "alpha": self.alpha_values,
            "beta": self.beta_values,
            "top_k": self.top_k,
        }

        return RankingSurfaceAnalysis(
            query_id=query_id,
            query_text=query_text,
            stage=stage,
            surfaces=RankingSurfaces(vector=[vector_surface], keyword=[keyword_surface], hybrid=hybrid_surface),
            ranking_trace=trace,
            aggregates=aggregates,
            sweep_config=sweep_config,
        )

    # --- Surface generation helpers -----------------------------------------

    def _build_vector_surface(self, docs: Sequence[RankingDocScore]) -> VectorSurface:
        values = self._sweep_values(self.vector_sweep)
        points: List[SurfacePoint] = []
        for x in values:
            scaled = [doc.vector_score * x for doc in docs]
            avg_score = sum(scaled) / len(scaled) if scaled else 0.0
            hit_ratio = self._hit_ratio(scaled, threshold=x)
            points.append(
                SurfacePoint(
                    x=round(x, 4),
                    score=round(avg_score, 4),
                    hit_ratio=round(hit_ratio, 4),
                )
            )
        return VectorSurface(param=self.vector_sweep.param, sweep=self.vector_sweep, points=points)

    def _build_keyword_surface(self, docs: Sequence[RankingDocScore]) -> KeywordSurface:
        values = self._sweep_values(self.keyword_sweep)
        points: List[SurfacePoint] = []
        for x in values:
            weighted = [doc.keyword_score * x for doc in docs]
            avg_score = sum(weighted) / len(weighted) if weighted else 0.0
            hit_ratio = self._hit_ratio([doc.keyword_score for doc in docs], threshold=x)
            points.append(
                SurfacePoint(
                    x=round(x, 4),
                    score=round(avg_score, 4),
                    hit_ratio=round(hit_ratio, 4),
                )
            )
        return KeywordSurface(param=self.keyword_sweep.param, sweep=self.keyword_sweep, points=points)

    def _build_hybrid_surface(
        self, docs: Sequence[RankingDocScore], baseline_top: Sequence[str]
    ) -> List[HybridSurfaceCell]:
        cells: List[HybridSurfaceCell] = []
        for alpha in self.alpha_values:
            for beta in self.beta_values:
                scores = [
                    HybridDocScore(
                        doc_id=doc.doc_id,
                        score=round(self._hybrid_score(doc.vector_score, doc.keyword_score, alpha, beta), 4),
                        rank=doc.rank,
                    )
                    for doc in docs
                ]
                hit_at_k = self._hit_at_k(scores, baseline_top)
                cells.append(HybridSurfaceCell(alpha=alpha, beta=beta, scores=scores, hit_at_k=hit_at_k))
        return cells

    # --- Trace & aggregates --------------------------------------------------

    def _build_trace(
        self, before: Sequence[RankingDocScore], after: Sequence[RankingDocScore]
    ) -> List[RankingMovement]:
        before_map = {doc.doc_id: doc for doc in before}
        after_map = {doc.doc_id: doc for doc in after}
        doc_ids = set(before_map.keys()) | set(after_map.keys())
        max_rank = max((doc.rank or 0 for doc in before_map.values() if doc.rank), default=0)
        max_rank = max(max_rank, max((doc.rank or 0 for doc in after_map.values() if doc.rank), default=0), len(doc_ids))

        def _sort_key(doc_id: str) -> Tuple[int, int, str]:
            before_rank = before_map.get(doc_id).rank if doc_id in before_map else None
            after_rank = after_map.get(doc_id).rank if doc_id in after_map else None
            return (
                before_rank or max_rank + 1,
                after_rank or max_rank + 1,
                doc_id,
            )

        movements: List[RankingMovement] = []
        for doc_id in sorted(doc_ids, key=_sort_key):
            before_doc = before_map.get(doc_id)
            after_doc = after_map.get(doc_id)
            rank_before = before_doc.rank if before_doc else None
            rank_after = after_doc.rank if after_doc else None

            if rank_before is not None and rank_after is not None:
                delta_rank = rank_before - rank_after
                direction = "static"
                if delta_rank > 0:
                    direction = "up"
                elif delta_rank < 0:
                    direction = "down"
                delta_score = (after_doc.hybrid_score or 0.0) - (before_doc.hybrid_score or 0.0)
            elif rank_before is None and rank_after is not None:
                delta_rank = None
                direction = "new"
                delta_score = after_doc.hybrid_score or 0.0
            elif rank_before is not None and rank_after is None:
                delta_rank = None
                direction = "out"
                delta_score = -(before_doc.hybrid_score or 0.0)
            else:  # pragma: no cover - guarded by doc_ids union
                delta_rank = None
                direction = "static"
                delta_score = 0.0

            trajectory = [r for r in (rank_before, rank_after) if r is not None]
            movement = MovementDelta(
                direction=direction,
                delta_rank=delta_rank,
                delta_score=round(delta_score, 4) if delta_score is not None else None,
                trajectory=trajectory or None,
            )
            movements.append(
                RankingMovement(
                    doc_id=doc_id,
                    rank_before=rank_before,
                    rank_after=rank_after,
                    score_before=self._snapshot(before_doc),
                    score_after=self._snapshot(after_doc),
                    movement=movement,
                )
            )
        return movements

    def _compute_aggregates(
        self, trace: Sequence[RankingMovement], hybrid_surface: Sequence[HybridSurfaceCell]
    ) -> RankingAggregates:
        stability = self._compute_stability(trace)
        swap_count = sum(1 for item in trace if item.movement.direction != "static")
        alpha_beta_optima = self._pick_optima(hybrid_surface)
        return RankingAggregates(
            stability_index=round(stability, 4),
            swap_count=swap_count,
            alpha_beta_optima=alpha_beta_optima,
        )

    def _snapshot(self, doc: Optional[RankingDocScore]) -> ScoreSnapshot:
        if not doc:
            return ScoreSnapshot()
        return ScoreSnapshot(
            vector=doc.vector_score,
            keyword=doc.keyword_score,
            hybrid=doc.hybrid_score,
        )

    def _pick_optima(self, cells: Sequence[HybridSurfaceCell]) -> List[AlphaBetaOptimum]:
        if not cells:
            return []
        best_value = max((cell.hit_at_k or 0.0) for cell in cells)
        winners = [
            cell for cell in cells if abs((cell.hit_at_k or 0.0) - best_value) < 1e-9
        ]
        winners = sorted(winners, key=lambda c: (c.alpha, c.beta))
        top_winners = winners[:3]
        return [
            AlphaBetaOptimum(alpha=cell.alpha, beta=cell.beta, metric="hit@k", value=round(cell.hit_at_k or 0.0, 4))
            for cell in top_winners
        ]

    # --- Utility methods -----------------------------------------------------

    def _normalize_hits(self, hits: Sequence[Mapping[str, Any] | RankingDocScore]) -> List[RankingDocScore]:
        normalized: List[RankingDocScore] = []
        for idx, raw in enumerate(hits):
            doc = RankingDocScore.model_validate(raw)
            hybrid_score = (
                doc.hybrid_score
                if doc.hybrid_score is not None
                else self._hybrid_score(doc.vector_score, doc.keyword_score, self.base_alpha, self.base_beta)
            )
            rank = doc.rank if doc.rank is not None else idx + 1
            normalized.append(
                RankingDocScore(
                    doc_id=doc.doc_id,
                    vector_score=float(doc.vector_score),
                    keyword_score=float(doc.keyword_score),
                    hybrid_score=round(hybrid_score, 4),
                    rank=rank,
                    metadata=doc.metadata or {},
                )
            )
        normalized.sort(key=lambda d: (d.rank or 0, d.doc_id))
        return normalized

    def _merge_docs(
        self, before: Sequence[RankingDocScore], after: Sequence[RankingDocScore]
    ) -> List[RankingDocScore]:
        merged: Dict[str, RankingDocScore] = {doc.doc_id: doc for doc in before}
        for doc in after:
            merged[doc.doc_id] = doc
        return list(sorted(merged.values(), key=lambda d: (d.rank or 0, d.doc_id)))

    def _top_doc_ids(self, docs: Sequence[RankingDocScore]) -> List[str]:
        ordered = sorted(docs, key=lambda d: (-(d.hybrid_score or 0.0), d.doc_id))
        return [doc.doc_id for doc in ordered[: self.top_k]]

    def _hybrid_score(self, vector_score: float, keyword_score: float, alpha: float, beta: Optional[float]) -> float:
        normalized_alpha = max(0.0, min(alpha, 1.0))
        normalized_beta = beta if beta is not None else max(0.0, 1.0 - normalized_alpha)
        return normalized_alpha * vector_score + normalized_beta * keyword_score

    def _sweep_values(self, sweep: SweepConfig) -> List[float]:
        start, end, step = sweep.start, sweep.end, sweep.step
        if step <= 0:
            return [start]
        values: List[float] = []
        current = start
        while current <= end + 1e-9:
            values.append(round(current, 6))
            current += step
        return values

    def _hit_ratio(self, scores: Sequence[float], *, threshold: float) -> float:
        if not scores:
            return 0.0
        hits = sum(1 for s in scores if s >= threshold)
        return hits / len(scores)

    def _hit_at_k(self, scores: Sequence[HybridDocScore], baseline_top: Sequence[str]) -> float:
        if not scores or not baseline_top:
            return 0.0
        ordered = sorted(scores, key=lambda s: (-s.score, s.doc_id))
        top_docs = [s.doc_id for s in ordered[: self.top_k]]
        overlap = len(set(top_docs) & set(baseline_top))
        return overlap / len(baseline_top)

    def _compute_stability(self, trace: Sequence[RankingMovement]) -> float:
        if not trace:
            return 1.0
        rank_candidates: List[int] = []
        for item in trace:
            if item.rank_before is not None:
                rank_candidates.append(item.rank_before)
            if item.rank_after is not None:
                rank_candidates.append(item.rank_after)
        max_rank_val = max(rank_candidates or [len(trace) or 1])
        deltas: List[int] = []
        for item in trace:
            if item.movement.delta_rank is not None:
                deltas.append(abs(item.movement.delta_rank))
        if not deltas or max_rank_val == 0:
            return 1.0
        normalized = sum(deltas) / (len(deltas) * max_rank_val)
        return max(0.0, 1.0 - normalized)

    def _unique_sorted(self, values: Iterable[float]) -> List[float]:
        unique = sorted({round(float(v), 4) for v in values})
        return unique or [0.0, 1.0]


__all__ = ["RankingSurfaceAnalyzer"]
