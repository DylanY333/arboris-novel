from __future__ import annotations

from copy import deepcopy
from typing import Any, Dict, List

from app.schemas.rag_author import AuthorOrchestratorV3Context
from app.schemas.story_engine import (
    PatternFeatureSignal,
    StoryEngineMeta,
    StoryEnginePayloadV3,
    TemplateContext,
)
from app.services.rag.material_grouping_service import group_materials
from app.services.story_engine.prompt_orchestrator import PromptOrchestrator


def _template(template_id: str = "tpl-1") -> TemplateContext:
    return TemplateContext(
        template_id=template_id,
        scene_type="reveal",
        beats=[{"id": "b1", "label": "hook"}],
        emotional_valence={"tension": "high"},
        pattern_features=[{"feature": "betrayal"}],
        source_refs=[{"source_type": "template", "id": template_id}],
        quality_score=0.8,
        selection_reason="ranked",
    )


def _pattern_feature(feature: str = "betrayal") -> PatternFeatureSignal:
    return PatternFeatureSignal(feature=feature, source="ce")


def _evaluator_context() -> Dict[str, Any]:
    return {
        "overall_score": 0.72,
        "mode": "auto",
        "scene_scores": {
            "hook_strength": {"score": 0.7, "rationale": "strong hook"},
            "pacing_tightness": {"score": 0.7, "rationale": "steady pace"},
            "conflict_intensity": {"score": 0.74, "rationale": "conflict present"},
            "emotional_curve": {"score": 0.71, "rationale": "emotional arc"},
            "clarity_coherence": {"score": 0.75, "rationale": "clear"},
        },
    }


def _material_groups(template: TemplateContext) -> Dict[str, Any]:
    context = AuthorOrchestratorV3Context()
    return group_materials(
        {
            "payload_v3": {
                "template_context": [template],
                "prior_events": [{"event_id": "evt-1", "summary": "recap"}],
                "constraints": ["keep tense tone"],
            },
            "orchestrator_context": context,
        }
    )


def _payload(
    *, template: TemplateContext, pattern: PatternFeatureSignal, evaluator_ctx: Dict[str, Any] | None = None
) -> StoryEnginePayloadV3:
    return StoryEnginePayloadV3(
        meta=StoryEngineMeta(project_id="proj-1"),
        template_context=template,
        pattern_feature_context=[pattern],
        toon_scene_structure={"nodes": []},
        evaluator_context=evaluator_ctx,
    )


def _families(blocks: List[Dict[str, Any]]) -> List[str]:
    return [block["prompt_family"] for block in blocks]


def test_material_groups_are_passed_through_in_order() -> None:
    template = _template()
    pattern = _pattern_feature()
    groups = _material_groups(template)
    payload_v3 = _payload(template=template, pattern=pattern, evaluator_ctx=_evaluator_context())

    blocks = PromptOrchestrator().build_prompts(payload_v3, material_groups=groups)

    assert _families(blocks)[:4] == ["outline", "scene_draft", "revision", "evaluator"]
    outline_slots = blocks[0]["slots"]
    assert list(outline_slots.keys())[:2] == ["template_context", "pattern_feature_context"]
    assert outline_slots["template_context"] == template
    assert outline_slots["pattern_feature_context"] == [pattern]
    assert outline_slots["prior_events"][0]["event_id"] == "evt-1"
    assert outline_slots["constraints"] == ["keep tense tone"]


def test_best_effort_omits_blocks_when_empty() -> None:
    payload_v3 = StoryEnginePayloadV3(meta=StoryEngineMeta(project_id="proj-empty"))

    blocks = PromptOrchestrator().build_prompts(payload_v3)

    assert blocks == []


def test_none_payload_returns_empty() -> None:
    blocks = PromptOrchestrator().build_prompts(None)

    assert blocks == []


def test_inputs_are_not_mutated() -> None:
    template = _template("tpl-immutable")
    pattern = _pattern_feature("stake")
    groups = _material_groups(template)
    payload_v3 = _payload(template=template, pattern=pattern, evaluator_ctx=_evaluator_context())
    payload_snapshot = payload_v3.model_dump()
    groups_snapshot = deepcopy(groups)

    PromptOrchestrator().build_prompts(payload_v3, material_groups=groups)

    assert payload_v3.model_dump() == payload_snapshot
    assert groups == groups_snapshot


def test_decision_trace_only_affects_debug_block() -> None:
    template = _template("tpl-trace")
    pattern = _pattern_feature("trace")
    groups = _material_groups(template)
    payload_with_trace = StoryEnginePayloadV3.model_construct(
        meta=StoryEngineMeta(project_id="proj-trace"),
        template_context=template,
        pattern_feature_context=[pattern],
        orchestrator_context=AuthorOrchestratorV3Context(decision_trace={"trace_id": "trace-1"}),
    )
    payload_without_trace = StoryEnginePayloadV3.model_construct(
        meta=StoryEngineMeta(project_id="proj-trace"),
        template_context=template,
        pattern_feature_context=[pattern],
    )
    orchestrator = PromptOrchestrator()

    with_trace = orchestrator.build_prompts(payload_with_trace, material_groups=groups)
    without_trace = orchestrator.build_prompts(payload_without_trace, material_groups=groups)

    non_debug = [block for block in with_trace if block["prompt_family"] != "debug"]
    assert non_debug == without_trace
    debug_blocks = [block for block in with_trace if block["prompt_family"] == "debug"]
    assert len(debug_blocks) == 1
    assert debug_blocks[0]["slots"]["decision_trace"] == {"trace_id": "trace-1"}


def test_no_new_paths_introduced_in_slots() -> None:
    template = _template("tpl-allowed")
    pattern = _pattern_feature("allowed")
    groups = _material_groups(template)
    payload_v3 = _payload(template=template, pattern=pattern, evaluator_ctx=_evaluator_context())
    allowed_slots = {
        "template_context",
        "pattern_feature_context",
        "toon_scene_structure",
        "evaluator_context",
        "character_context",
        "worldbook_context",
        "prior_events",
        "constraints",
        "decision_trace",
    }

    blocks = PromptOrchestrator().build_prompts(payload_v3, material_groups=groups)

    for block in blocks:
        assert set(block.keys()) == {"prompt_family", "slots"}
        assert set(block["slots"].keys()).issubset(allowed_slots)
