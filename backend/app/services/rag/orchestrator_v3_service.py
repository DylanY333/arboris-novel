from __future__ import annotations

import logging
from typing import Any, Callable, Dict, List, Mapping, Optional, Sequence

from ...schemas.rag_author import (
    AuthorOrchestratorV3Context,
    AuthorRagHit,
    AuthorSceneRequest,
    AuthorTemplateBlock,
    IntentSignals,
    OrchestratorV3Candidate,
    OrchestratorV3Iteration,
    PatternFitSignal,
    RagAuthorSceneV3Request,
    RagAuthorSceneV3Response,
)
from ...schemas.scene_evaluator import SceneEvaluationResult, DimensionScore
from ...schemas.template_ranking import TemplateRankingResult
from ..rag_engine_service import RagEngineService, get_default_rag_engine
from .author_orchestrator_service import AuthorRagOrchestratorService
from .orchestrator_trace_builder import OrchestratorDecisionTraceBuilder
from .query_planner_service import QueryPlannerService
from .template_ranking_service import TemplateRankingService

logger = logging.getLogger(__name__)


def _legacy_build_query_plan(payload: AuthorSceneRequest) -> List[Dict[str, Any]]:
    """
    Legacy inline query planning logic previously hosted on AuthorRagOrchestratorService._build_query_plan.
    Kept here as a baseline to validate the extracted QueryPlannerService.
    """
    base_brief = (payload.outline_node_brief or "").strip()
    character_hint = ", ".join(payload.focus_characters) if payload.focus_characters else ""
    tag_hint = ", ".join(payload.world_tags) if payload.world_tags else ""
    tone_hint = payload.tone or ""
    stakes_hint = f"stakes level {payload.stakes_level}" if payload.stakes_level else ""
    scene_label = payload.scene_type or "scene beat"

    main_query_parts = [scene_label, tone_hint, stakes_hint, base_brief]
    if character_hint:
        main_query_parts.append(f"characters: {character_hint}")
    if tag_hint:
        main_query_parts.append(f"world: {tag_hint}")
    primary_query = " | ".join([p for p in main_query_parts if p])

    plan: List[Dict[str, Any]] = []
    if primary_query:
        plan.append(
            {
                "label": "scene_pulse",
                "query": primary_query,
                "top_k": payload.per_query_top_k,
                "focus": {"scene_type": payload.scene_type, "tone": tone_hint or None, "stakes": payload.stakes_level},
            }
        )

    if payload.focus_characters:
        character_query = " ".join(
            [
                "/".join(payload.focus_characters),
                tone_hint,
                "conflict" if payload.stakes_level and payload.stakes_level >= 3 else "bond",
                base_brief,
            ]
        ).strip()
        plan.append(
            {
                "label": "character_focus",
                "query": character_query or primary_query or scene_label,
                "top_k": payload.per_query_top_k,
                "focus": {"characters": payload.focus_characters, "stakes": payload.stakes_level},
            }
        )

    if tag_hint:
        world_query = " ".join([tag_hint, tone_hint, scene_label, "world detail", base_brief]).strip()
        plan.append(
            {
                "label": "world_flavor",
                "query": world_query or primary_query or tag_hint,
                "top_k": max(8, payload.per_query_top_k // 2),
                "focus": {"tags": payload.world_tags},
            }
        )

    if not plan:
        plan.append(
            {
                "label": "fallback",
                "query": scene_label,
                "top_k": payload.per_query_top_k,
                "focus": {},
            }
        )
    return plan


class AuthorOrchestratorV3Service:
    """
    Intent-aware, evaluator-aware orchestrator (NS-RAG-015) that layers intent, evaluator, and pattern fit signals
    on top of Template Ranking (NS-RAG-046) to produce traceable multi-objective scores.
    """

    def __init__(
        self,
        rag_engine: Optional[RagEngineService] = None,
        rag_orchestrator: Optional[AuthorRagOrchestratorService] = None,
        template_ranker: Optional[TemplateRankingService] = None,
        trace_builder: Optional[OrchestratorDecisionTraceBuilder] = None,
        trace_clock: Optional[Callable[[], Any]] = None,
    ) -> None:
        inferred_rag_engine = rag_engine or getattr(rag_orchestrator, "rag_engine", None)
        self.rag_engine = inferred_rag_engine or get_default_rag_engine()
        self.rag_orchestrator = rag_orchestrator or AuthorRagOrchestratorService(self.rag_engine)
        self.template_ranker = template_ranker or TemplateRankingService()
        self.query_planner = QueryPlannerService()
        if hasattr(self.rag_orchestrator, "_build_query_plan"):
            self.rag_orchestrator._build_query_plan = self.query_planner.plan
        self.trace_builder = trace_builder or OrchestratorDecisionTraceBuilder(clock=trace_clock)

    async def run_scene(self, payload: RagAuthorSceneV3Request) -> RagAuthorSceneV3Response:
        rag_result = await self._run_rag_if_needed(payload)
        rag_hits = payload.rag_hits or (rag_result.raw_hits if rag_result else [])
        query_plan = rag_result.query_plan if rag_result else []
        groups = rag_result.groups if rag_result else []

        baseline_ranking = self._rank_templates(payload.templates, payload.pattern_features)
        intent_signals = self._build_intent_signals(payload)
        iteration = self._score_iteration(
            templates=payload.templates,
            ranking=baseline_ranking,
            intent=intent_signals,
            evaluator=payload.evaluator_result,
            pattern_fit=payload.pattern_fit,
            rag_hits=rag_hits,
            scene_type=payload.scene_type,
        )
        candidates = iteration.candidates

        decision_trace = self.trace_builder.build_trace(
            project_id=payload.project_id,
            novel_id=payload.novel_id,
            scene_type=payload.scene_type,
            iteration_id=iteration.iteration_id,
            candidates=candidates,
            max_results=payload.max_results,
            ranking=baseline_ranking,
            intent=intent_signals,
            rag_hits=rag_hits,
            material_groups=groups,
        )
        iteration.inputs = dict(iteration.inputs or {})
        iteration.inputs["decision_trace"] = decision_trace

        context = AuthorOrchestratorV3Context(
            rag_hits=rag_hits,
            query_plan=query_plan,
            template_candidates=candidates,
            groups=groups,
            iterations=[iteration],
            intent=intent_signals,
            evaluator_context=payload.evaluator_result.to_evaluator_context() if payload.evaluator_result else None,
            pattern_fit=payload.pattern_fit,
        )

        return RagAuthorSceneV3Response(
            project_id=payload.project_id,
            novel_id=payload.novel_id,
            chapter_id=payload.chapter_id,
            scene_type=payload.scene_type,
            template_candidates=candidates[: payload.max_results],
            rag_hits=rag_hits[: payload.max_results] if payload.max_results else rag_hits,
            query_plan=query_plan,
            groups=groups,
            orchestrator_context=context,
        )

    async def _run_rag_if_needed(self, payload: RagAuthorSceneV3Request):
        if payload.rag_hits:
            return None
        try:
            rag_request = AuthorSceneRequest(
                project_id=payload.project_id,
                novel_id=payload.novel_id,
                chapter_id=payload.chapter_id,
                scene_type=payload.scene_type,
                tone=payload.tone,
                stakes_level=payload.stakes_level,
                outline_node_brief=payload.outline_node_brief,
                focus_characters=payload.focus_characters,
                world_tags=payload.world_tags,
                max_results=payload.max_results,
                per_query_top_k=payload.per_query_top_k,
                min_score=payload.min_score,
            )
            return await self.rag_orchestrator.run_scene(rag_request)
        except Exception as exc:  # pragma: no cover - defensive
            logger.warning("orchestrator v3 rag fallback failed: %s", exc)
            return None

    def _rank_templates(
        self, templates: Sequence[AuthorTemplateBlock], pattern_features: Sequence[str]
    ) -> Dict[str, TemplateRankingResult]:
        if not templates:
            return {}
        ranked = self.template_ranker.rank_templates(
            [t.model_dump() if hasattr(t, "model_dump") else t for t in templates],
            intent_features=pattern_features or None,
        )
        return {r.template_id: r for r in ranked}

    def _score_iteration(
        self,
        *,
        templates: Sequence[AuthorTemplateBlock],
        ranking: Mapping[str, TemplateRankingResult],
        intent: IntentSignals,
        evaluator: Optional[SceneEvaluationResult],
        pattern_fit: Optional[PatternFitSignal],
        rag_hits: Sequence[AuthorRagHit],
        scene_type: Optional[str],
    ) -> OrchestratorV3Iteration:
        candidates: List[OrchestratorV3Candidate] = []
        penalties_applied: List[Dict[str, Any]] = []
        for template in templates:
            baseline = ranking.get(template.template_id)
            candidate = self._score_candidate(
                template=template,
                baseline=baseline,
                intent=intent,
                evaluator=evaluator,
                pattern_fit=pattern_fit,
                rag_hits=rag_hits,
                scene_type=scene_type,
            )
            penalties_applied.extend(candidate.penalties)
            candidates.append(candidate)

        candidates.sort(key=lambda c: (-c.total_score, c.template_id))
        return OrchestratorV3Iteration(
            iteration_id="pass_1",
            intent=intent,
            evaluator_mode=evaluator.mode if evaluator else "degraded",
            penalties_applied=penalties_applied,
            candidates=candidates,
            inputs={"scene_type": scene_type, "intent": intent.model_dump()},
        )

    def _score_candidate(
        self,
        *,
        template: AuthorTemplateBlock,
        baseline: Optional[TemplateRankingResult],
        intent: IntentSignals,
        evaluator: Optional[SceneEvaluationResult],
        pattern_fit: Optional[PatternFitSignal],
        rag_hits: Sequence[AuthorRagHit],
        scene_type: Optional[str],
    ) -> OrchestratorV3Candidate:
        template_rank_score = self._normalize_score((baseline.score if baseline else template.quality_score) or 0.0)
        intent_match_score = self._intent_match_score(template, intent)
        fit_score = self._fit_score(pattern_fit)
        evaluator_feedback_score = self._evaluator_feedback_score(evaluator)
        retrieval_support_score = self._retrieval_support_score(rag_hits)

        penalties = list(self._intent_penalties(intent))
        if evaluator is None or evaluator.mode == "degraded":
            penalties.append({"reason": "evaluator_degraded", "value": 10})
        if scene_type and template.scene_type and scene_type != template.scene_type:
            penalties.append({"reason": "scene_type_conflict", "value": 15})
        if template.quality_score is None:
            penalties.append({"reason": "stale_template_metadata", "value": 8})
        penalties.extend(list(pattern_fit.penalties if pattern_fit else []))
        penalty_total = sum(self._as_penalty_value(p) for p in penalties)

        raw_total = 100.0 * (
            0.30 * template_rank_score
            + 0.25 * intent_match_score
            + 0.20 * fit_score
            + 0.15 * evaluator_feedback_score
            + 0.10 * retrieval_support_score
        )
        total_score = self._clamp(raw_total - penalty_total, 0.0, 100.0)

        selection_reason = self._selection_reason(
            template_rank_score=template_rank_score,
            intent_match_score=intent_match_score,
            evaluator_feedback_score=evaluator_feedback_score,
            fit_score=fit_score,
            retrieval_support_score=retrieval_support_score,
            penalties=penalties,
        )
        trace = {
            "template_rank_score": round(template_rank_score, 4),
            "intent_match_score": round(intent_match_score, 4),
            "fit_score": round(fit_score, 4),
            "evaluator_feedback_score": round(evaluator_feedback_score, 4),
            "retrieval_support_score": round(retrieval_support_score, 4),
            "penalties": penalties,
            "penalty_total": penalty_total,
            "baseline_trace": baseline.trace if baseline else {},
            "weight_profile_id": getattr(baseline, "weight_profile_id", None),
        }

        return OrchestratorV3Candidate(
            template_id=template.template_id,
            scene_type=template.scene_type,
            total_score=round(total_score, 4),
            template_rank_score=round(template_rank_score, 4),
            intent_match_score=round(intent_match_score, 4),
            fit_score=round(fit_score, 4),
            evaluator_feedback_score=round(evaluator_feedback_score, 4),
            retrieval_support_score=round(retrieval_support_score, 4),
            penalties=penalties,
            selection_reason=selection_reason,
            beats=template.beats,
            emotional_valence=template.emotional_valence,
            pattern_features=template.pattern_features,
            source_refs=template.source_refs,
            trace=trace,
        )

    def _intent_match_score(self, template: AuthorTemplateBlock, intent: IntentSignals) -> float:
        features = self._normalized_features(template.pattern_features)
        emotional_shape = (template.emotional_valence or {}).get("shape", "")

        signals: List[float] = []
        if intent.tone:
            signals.append(self._feature_match_score(features, intent.tone, emotional_shape))
        if intent.tension_curve:
            signals.append(self._feature_match_score(features, intent.tension_curve, emotional_shape))
        if intent.pacing_expectation:
            signals.append(self._feature_match_score(features, intent.pacing_expectation, emotional_shape))
        if intent.emotional_arc:
            signals.append(self._feature_match_score(features, intent.emotional_arc, emotional_shape))

        if not signals:
            return 0.0
        return self._clamp(sum(signals) / len(signals), 0.0, 1.0)

    def _feature_match_score(self, features: Sequence[str], signal: str, emotional_shape: str) -> float:
        normalized_signal = self._normalize_label(signal)
        if not normalized_signal:
            return 0.0
        if normalized_signal in features or normalized_signal in (emotional_shape or ""):
            return 1.0
        partial = any(normalized_signal in feat or feat in normalized_signal for feat in features)
        if partial:
            return 0.7
        if emotional_shape and normalized_signal in self._normalize_label(emotional_shape):
            return 0.7
        return 0.25 if features else 0.0

    def _fit_score(self, pattern_fit: Optional[PatternFitSignal]) -> float:
        if not pattern_fit:
            return 0.0
        return self._normalize_score(pattern_fit.pattern_fit_score)

    def _evaluator_feedback_score(self, evaluator: Optional[SceneEvaluationResult]) -> float:
        if evaluator is None:
            return 0.0
        weights: Dict[str, float] = {
            "hook_strength": 0.30,
            "pacing_tightness": 0.20,
            "conflict_intensity": 0.20,
            "emotional_curve": 0.20,
            "scene_clarity": 0.10,
        }
        total_weight = sum(weights.values())
        accumulator = 0.0
        for key, weight in weights.items():
            dimension = evaluator.scene_scores.get(key)
            if isinstance(dimension, DimensionScore):
                accumulator += weight * self._normalize_score(dimension.score)
        return self._clamp(accumulator / total_weight if total_weight else 0.0, 0.0, 1.0)

    def _retrieval_support_score(self, rag_hits: Sequence[AuthorRagHit]) -> float:
        if not rag_hits:
            return 0.0
        normalized_hits = [self._normalize_score(hit.hybrid_score or hit.vector_score or hit.keyword_score or 0.0) for hit in rag_hits]
        if not normalized_hits:
            return 0.0
        return self._clamp(sum(normalized_hits) / len(normalized_hits), 0.0, 1.0)

    def _intent_penalties(self, intent: IntentSignals) -> List[Dict[str, Any]]:
        penalties: List[Dict[str, Any]] = []
        missing = [
            ("tone", intent.tone),
            ("tension_curve", intent.tension_curve),
            ("pacing_expectation", intent.pacing_expectation),
            ("emotional_arc", intent.emotional_arc),
        ]
        for label, value in missing:
            if not value:
                penalties.append({"reason": f"missing_{label}", "value": 5})
        return penalties

    def _selection_reason(
        self,
        *,
        template_rank_score: float,
        intent_match_score: float,
        evaluator_feedback_score: float,
        fit_score: float,
        retrieval_support_score: float,
        penalties: Sequence[Mapping[str, Any]],
    ) -> str:
        reasons = [
            f"baseline={template_rank_score:.2f}",
            f"intent={intent_match_score:.2f}",
            f"fit={fit_score:.2f}",
            f"eval={evaluator_feedback_score:.2f}",
            f"retrieval={retrieval_support_score:.2f}",
        ]
        if penalties:
            penalty_labels = ",".join(sorted({p.get("reason", "") for p in penalties if p.get("reason")}))
            reasons.append(f"penalties={penalty_labels}")
        return "; ".join(reasons)

    def _build_intent_signals(self, payload: RagAuthorSceneV3Request) -> IntentSignals:
        return IntentSignals(
            tone=payload.tone,
            tension_curve=payload.tension_curve,
            pacing_expectation=payload.pacing_expectation,
            emotional_arc=payload.emotional_arc,
        )

    def _normalized_features(self, features: Sequence[Dict[str, Any]]) -> List[str]:
        normalized: List[str] = []
        for feat in features or []:
            if isinstance(feat, dict):
                name = feat.get("feature") or feat.get("name") or feat.get("label")
            else:
                name = feat
            normalized.append(self._normalize_label(name))
        return [f for f in normalized if f]

    def _normalize_score(self, value: Optional[float]) -> float:
        if value is None:
            return 0.0
        try:
            numeric = float(value)
        except (TypeError, ValueError):
            return 0.0
        if numeric <= 1.0:
            return self._clamp(numeric, 0.0, 1.0)
        if numeric <= 10.0:
            return self._clamp(numeric / 10.0, 0.0, 1.0)
        return self._clamp(numeric / 100.0, 0.0, 1.0)

    def _normalize_label(self, value: Optional[str]) -> str:
        return str(value).strip().lower().replace(" ", "_") if value else ""

    def _as_penalty_value(self, penalty: Mapping[str, Any]) -> float:
        try:
            return float(penalty.get("value", 0.0))
        except Exception:
            return 0.0

    def _clamp(self, value: float, lower: float, upper: float) -> float:
        return min(max(value, lower), upper)


__all__ = ["AuthorOrchestratorV3Service", "_legacy_build_query_plan"]
