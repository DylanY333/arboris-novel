from __future__ import annotations

import asyncio

from app.schemas.rag_author import (
    AuthorRagHit,
    AuthorSceneRagResult,
    AuthorTemplateBlock,
    IntentSignals,
    OrchestratorV3Candidate,
    RagAuthorSceneV3Request,
)
from app.schemas.scene_evaluator import DimensionScore, SceneEvaluationResult
from app.schemas.template_ranking import TemplateRankingResult, TemplateSubscores
from app.services.rag.orchestrator_trace_builder import OrchestratorDecisionTraceBuilder
from app.services.rag.orchestrator_v3_service import AuthorOrchestratorV3Service


def _ranking_result(
    template_id: str, score: float, degraded: list[str] | None = None, trace_id: str | None = None
) -> TemplateRankingResult:
    return TemplateRankingResult(
        template_id=template_id,
        scene_type="reveal",
        score=score,
        subscores=TemplateSubscores(conflict=50, pattern=60, toon=70, ce=80),
        penalties=[],
        trace={"trace_id": trace_id} if trace_id else {},
        conflict_trace=[],
        source_refs=[{"source": "lib"}],
        weight_profile_id=None,
        degraded_reasons=degraded or [],
        total_score=score,
        pattern_feature_score=0.6,
        conflict_score=0.5,
        quality_reliability_score=0.7,
        context_match_score=0.8,
        applied_penalties=[],
    )


def _candidate(template_id: str, total: float, penalties: list[dict] | None = None) -> AuthorTemplateBlock:
    return AuthorTemplateBlock(
        template_id=template_id,
        scene_type="reveal",
        beats=[],
        emotional_valence=None,
        pattern_features=[{"feature": "tense"}],
        source_refs=[{"source": "lib"}],
        quality_score=0.8,
        selection_reason="library",
    )


def _scene_eval() -> SceneEvaluationResult:
    return SceneEvaluationResult(
        overall_score=0.8,
        scene_scores={
            "hook_strength": DimensionScore(score=8, rationale="hooky"),
            "pacing_tightness": DimensionScore(score=7, rationale="tight"),
            "conflict_intensity": DimensionScore(score=6, rationale="clash"),
            "emotional_curve": DimensionScore(score=7, rationale="curve"),
            "scene_clarity": DimensionScore(score=8, rationale="clear"),
        },
        mode="full",
    )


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
            results.append(_ranking_result(str(tpl_id), base_score, degraded=[], trace_id=f"rank-{tpl_id}"))
        results.sort(key=lambda r: (-r.score, r.template_id))
        return results


def test_decision_trace_builder_emits_selected_and_discarded_items():
    builder = OrchestratorDecisionTraceBuilder(clock=lambda: "fixed-clock")
    ranking = {
        "tpl-a": _ranking_result("tpl-a", 88.0, degraded=["stale"], trace_id="rank-1"),
        "tpl-b": _ranking_result("tpl-b", 72.0, degraded=[]),
    }
    trace = builder.build_trace(
        project_id="proj-1",
        novel_id="novel-1",
        scene_type="reveal",
        iteration_id="pass_1",
        candidates=[
            _convert_to_candidate(
                ranking["tpl-a"],
                selection_reason="baseline=0.88; intent=0.90",
                penalties=[{"reason": "scene_type_conflict", "value": 15}],
            ),
            _convert_to_candidate(
                ranking["tpl-b"], selection_reason="baseline=0.72; intent=0.80", penalties=[]
            ),
        ],
        max_results=1,
        ranking=ranking,
        intent=IntentSignals(tone="tense"),
        rag_hits=[AuthorRagHit(doc_id="doc-1", content="stub", hybrid_score=0.5)],
        material_groups=[],
    )

    assert trace["trace_id"] == "orchestrator|v3|proj-1|novel-1|reveal|pass_1"
    assert trace["metadata"]["trace_timestamp"] == "fixed-clock"
    assert trace["selected_items"][0]["item_id"] == "tpl-a"
    assert trace["selected_items"][0]["degradation_flags"] == ["stale"]
    assert trace["selected_items"][0]["reasons"][0]["reason_code"] == "relevance_high"
    assert trace["discarded_items"][0]["item_id"] == "tpl-b"
    assert "low_confidence" in trace["discarded_items"][0]["discard_reason_codes"]
    assert [f["code"] for f in trace["scoring_factors"]] == [
        "baseline_rank",
        "evaluator_feedback",
        "intent_alignment",
        "pattern_fit",
        "retrieval_support",
    ]


def test_orchestrator_service_injects_decision_trace_without_affecting_ordering():
    service = AuthorOrchestratorV3Service(
        rag_orchestrator=_StubRagOrchestrator(hybrid_score=0.7),
        template_ranker=_StubTemplateRanker({"tpl-1": 80.0, "tpl-2": 70.0}),
        trace_builder=OrchestratorDecisionTraceBuilder(clock=lambda: "clock"),
    )
    payload = RagAuthorSceneV3Request(
        project_id="proj-2",
        scene_type="reveal",
        templates=[_candidate("tpl-1", 0.8), _candidate("tpl-2", 0.7)],
        evaluator_result=_scene_eval(),
        max_results=1,
    )

    result = asyncio.run(service.run_scene(payload))
    iteration = result.orchestrator_context.iterations[0]
    trace = iteration.inputs.get("decision_trace")

    assert trace is not None
    assert trace["metadata"]["trace_timestamp"] == "clock"
    assert trace["selected_items"][0]["item_id"] == result.template_candidates[0].template_id
    discarded_ids = {item["item_id"] for item in trace["discarded_items"]}
    assert len(iteration.candidates) == 2
    assert iteration.candidates[1].template_id in discarded_ids


def _convert_to_candidate(
    source: TemplateRankingResult, selection_reason: str, penalties: list[dict] | None = None
) -> OrchestratorV3Candidate:
    applied_penalties = penalties if penalties is not None else source.penalties
    penalty_total = sum(p.get("value", 0) for p in applied_penalties)
    return OrchestratorV3Candidate(
        template_id=source.template_id,
        scene_type=source.scene_type,
        total_score=source.score,
        template_rank_score=source.score / 100.0,
        intent_match_score=0.8,
        fit_score=0.6,
        evaluator_feedback_score=0.7,
        retrieval_support_score=0.5,
        penalties=applied_penalties,
        selection_reason=selection_reason,
        beats=[],
        emotional_valence=None,
        pattern_features=[{"feature": "tense"}],
        source_refs=source.source_refs,
        trace={"penalty_total": penalty_total, "baseline_trace": source.trace},
    )
