from __future__ import annotations

import asyncio

import pytest

from app.schemas.rag_author import (
    AuthorRagHit,
    AuthorSceneRagResult,
    AuthorTemplateBlock,
    PatternFitSignal,
    RagAuthorSceneV3Request,
)
from app.schemas.scene_evaluator import DimensionScore, SceneEvaluationResult
from app.schemas.template_ranking import TemplateRankingResult, TemplateSubscores
from app.services.rag.orchestrator_v3_service import AuthorOrchestratorV3Service


class _StubRagOrchestrator:
    def __init__(self, hybrid_score: float = 0.9) -> None:
        self.hybrid_score = hybrid_score

    async def run_scene(self, payload):
        hit = AuthorRagHit(doc_id="doc-1", content="stub hit", hybrid_score=self.hybrid_score)
        return AuthorSceneRagResult(
            project_id=payload.project_id,
            novel_id=payload.novel_id,
            chapter_id=payload.chapter_id,
            scene_type=payload.scene_type,
            query_plan=[{"label": "stub"}],
            raw_hits=[hit],
            groups=[],
        )


class _StubTemplateRanker:
    def __init__(self, scores: dict[str, float]) -> None:
        self.scores = scores

    def rank_templates(self, templates, intent_features=None, context_match_score=None):
        results = []
        for tpl in templates:
            tpl_id = tpl.get("template_id") or tpl.get("id")
            base_score = self.scores.get(str(tpl_id), 70.0)
            results.append(
                TemplateRankingResult(
                    template_id=str(tpl_id),
                    scene_type=tpl.get("scene_type"),
                    score=base_score,
                    subscores=TemplateSubscores(conflict=base_score, pattern=base_score, toon=base_score, ce=base_score),
                    penalties=[],
                    trace={"stub": True},
                    conflict_trace=[],
                    source_refs=tpl.get("source_refs") or [],
                    weight_profile_id=None,
                    degraded_reasons=[],
                    total_score=base_score,
                    pattern_feature_score=base_score / 100.0,
                    conflict_score=base_score / 100.0,
                    quality_reliability_score=base_score / 100.0,
                    context_match_score=1.0,
                    applied_penalties=[],
                )
            )
        return results


def _make_eval(mode: str = "full") -> SceneEvaluationResult:
    return SceneEvaluationResult(
        overall_score=0.8,
        scene_scores={
            "hook_strength": DimensionScore(score=8, rationale="hooky"),
            "pacing_tightness": DimensionScore(score=7, rationale="tight"),
            "conflict_intensity": DimensionScore(score=6, rationale="clash"),
            "emotional_curve": DimensionScore(score=7, rationale="curve"),
            "scene_clarity": DimensionScore(score=8, rationale="clear"),
        },
        mode=mode,
    )


def _template(template_id: str, scene_type: str, features: list[str], emotional_shape: str = "steady-rise") -> AuthorTemplateBlock:
    return AuthorTemplateBlock(
        template_id=template_id,
        scene_type=scene_type,
        beats=[{"index": 1, "label": "beat"}],
        emotional_valence={"shape": emotional_shape, "tone": features[0]},
        pattern_features=[{"feature": f} for f in features],
        source_refs=[{"source": "lib"}],
        quality_score=0.8,
        selection_reason="library",
    )


def test_orchestrator_v3_deterministic_scoring():
    template_strong_intent = _template("tpl-strong", "reveal", ["tense", "steady-rise", "tight", "rise-crash-recover"])
    template_weak_intent = _template("tpl-weak", "reveal", ["light"])

    service = AuthorOrchestratorV3Service(
        rag_orchestrator=_StubRagOrchestrator(hybrid_score=0.9),
        template_ranker=_StubTemplateRanker({"tpl-strong": 70.0, "tpl-weak": 70.0}),
    )
    payload = RagAuthorSceneV3Request(
        project_id="proj-1",
        scene_type="reveal",
        tone="tense",
        tension_curve="steady-rise",
        pacing_expectation="tight",
        emotional_arc="rise-crash-recover",
        pattern_features=["steady-rise", "tight", "tense"],
        templates=[template_strong_intent, template_weak_intent],
        evaluator_result=_make_eval(),
        pattern_fit=PatternFitSignal(pattern_fit_score=80, subscores={}, penalties=[]),
    )

    result = asyncio.run(service.run_scene(payload))

    assert result.template_candidates[0].template_id == "tpl-strong"
    assert result.template_candidates[0].total_score == pytest.approx(81.8, rel=1e-3)
    assert result.template_candidates[1].total_score < result.template_candidates[0].total_score
    iteration = result.orchestrator_context.iterations[0]
    assert iteration.candidates[0].trace["penalty_total"] == 0


def test_orchestrator_v3_prefers_intent_aligned_candidate():
    template_match = _template("tpl-match", "reveal", ["tense", "tight", "steady-rise"])
    template_mismatch = _template("tpl-mismatch", "reveal", ["light", "slow"], emotional_shape="flat")

    service = AuthorOrchestratorV3Service(
        rag_orchestrator=_StubRagOrchestrator(hybrid_score=0.7),
        template_ranker=_StubTemplateRanker({"tpl-match": 70.0, "tpl-mismatch": 90.0}),
    )
    payload = RagAuthorSceneV3Request(
        project_id="proj-2",
        scene_type="reveal",
        tone="tense",
        tension_curve="steady-rise",
        pacing_expectation="tight",
        emotional_arc="rise-crash-recover",
        pattern_features=["steady-rise", "tight", "tense"],
        templates=[template_match, template_mismatch],
        evaluator_result=_make_eval(),
        pattern_fit=PatternFitSignal(pattern_fit_score=82, subscores={}, penalties=[]),
    )

    result = asyncio.run(service.run_scene(payload))

    assert result.template_candidates[0].template_id == "tpl-match"
    assert result.template_candidates[0].total_score > result.template_candidates[1].total_score
    assert "baseline=" in result.template_candidates[0].selection_reason
    assert result.orchestrator_context.iterations[0].candidates[0].trace["template_rank_score"] >= 0.7
