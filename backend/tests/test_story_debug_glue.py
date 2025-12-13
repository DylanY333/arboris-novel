from __future__ import annotations

import asyncio
from copy import deepcopy
from typing import Any, Dict, Optional

from app.schemas.rag_author import AuthorRagHit, AuthorTemplateBlock, RagAuthorSceneV2Response
from app.schemas.story_engine import (
    ChapterRequest,
    MergedContext,
    OrchestratorContext,
    PatternFeatureSignal,
    StoryEngineGenerationSettings,
    StoryEngineMeta,
    StoryEnginePayloadV3,
    TemplateContext,
    WorldbookContext,
    WorldbookContextEntity,
)
from app.services.story_engine.story_auto_rag_service import StoryAutoRagService
from app.services.story_engine.story_debug_glue import build_debug_snapshot
from app.services.story_engine_service import StoryEngineService


class _FakeOrchestrator:
    def __init__(self) -> None:
        self.seen_payload: Optional[Any] = None

    async def run_scene(self, payload):
        self.seen_payload = payload
        template = AuthorTemplateBlock(
            template_id="tpl-debug",
            scene_type=payload.scene_type,
            beats=[{"index": 1, "label": "beat-1"}],
            emotional_valence={"shape": "rise"},
            pattern_features=[{"feature": "template-hook"}],
            source_refs=[{"source": "fake-lib"}],
            quality_score=0.95,
            selection_reason="fake-template",
        )
        hit = AuthorRagHit(doc_id="doc-debug", content="debug hit", hybrid_score=0.91)
        return RagAuthorSceneV2Response(
            project_id=payload.project_id,
            novel_id=payload.novel_id,
            chapter_id=payload.chapter_id,
            scene_type=payload.scene_type,
            template=template,
            pattern_features=list(payload.pattern_features or []),
            hits=[hit],
            query_plan=[{"label": "auto"}],
            groups=[],
            ce_metadata={"source": "ce"},
        )


class _StubWorldbookService:
    async def get_context(self, *, project_id, novel_id, chapter_id) -> Dict[str, Any]:
        return {"world_entities": [], "characters": [], "items": [], "events": []}


class _StubLLMService:
    async def get_llm_response(self, **kwargs):
        return "generated", {"tokens": 10}


def _build_sample_payload_v3(model_name: str = "gpt-sim") -> StoryEnginePayloadV3:
    return StoryEnginePayloadV3(
        meta=StoryEngineMeta(project_id="proj-1", novel_id="novel-1", chapter_id="chap-1", scene_id="scene-1"),
        scene_type="battle",
        template_context=TemplateContext(template_id="tpl-1", scene_type="battle"),
        worldbook_context=WorldbookContext(
            entities=[WorldbookContextEntity(id="w-1", name="hero", entity_type="character")]
        ),
        pattern_feature_context=[PatternFeatureSignal(feature="hook", source="template")],
        orchestrator_context=OrchestratorContext(auto_rag_trace={"steps": [1]}, rag_hits=[]),
        evaluator_context={"scores": {"pace": 0.8}},
        merged_context=MergedContext(characters=[], worldbook=[], rag=[], story=None),
        merged_context_text="merged text",
        generation_settings=StoryEngineGenerationSettings(model=model_name),
    )


def test_build_debug_snapshot_fields():
    payload_v3 = _build_sample_payload_v3()
    orchestrator_trace = {"trace": ["a", "b"]}
    eval_context = {"scores": {"pace": 0.9}}
    snapshot = build_debug_snapshot(
        payload_v3=payload_v3,
        orchestrator_trace=orchestrator_trace,
        eval_context=eval_context,
        worldbook_context=payload_v3.worldbook_context,
        previous_payload_v3=payload_v3,
    )

    metadata = snapshot["metadata"]
    assert metadata["chapter_id"] == "chap-1"
    assert metadata.get("scene_id") == "scene-1"
    assert metadata["model"] == "gpt-sim"
    assert "timestamp" in metadata

    contexts = snapshot["contexts"]
    for key in ("merged", "template", "pattern", "orchestrator", "worldbook", "evaluator"):
        assert key in contexts
    assert snapshot["trace"] == orchestrator_trace
    assert snapshot["diff"] is not None


def test_story_engine_debug_flag_preserves_output():
    service = StoryEngineService(None)
    service.worldbook_service = _StubWorldbookService()
    service.llm_service = _StubLLMService()
    fake_orchestrator = _FakeOrchestrator()
    service.auto_rag_service = StoryAutoRagService(orchestrator=fake_orchestrator)

    payload = ChapterRequest(
        project_id="proj-debug",
        novel_id="novel-debug",
        chapter_id="chap-debug",
        chapter_brief="A duel begins",
        meta={"scene_type": "confrontation"},
        rag_top_k=3,
    )

    response_normal = asyncio.run(service.generate_chapter(payload))
    response_debug = asyncio.run(service.generate_chapter(payload, debug=True))

    assert response_normal.text == response_debug.text
    normal_dump = response_normal.payload_v3.model_dump()
    debug_dump = response_debug.payload_v3.model_dump()
    normal_trace = normal_dump.get("orchestrator_context", {}).get("auto_rag_trace", {})
    debug_trace = debug_dump.get("orchestrator_context", {}).get("auto_rag_trace", {})
    if isinstance(normal_trace, dict):
        normal_trace.pop("timestamp", None)
    if isinstance(debug_trace, dict):
        debug_trace.pop("timestamp", None)
    assert normal_dump == debug_dump
    assert not hasattr(response_normal, "debug_snapshot")
    assert getattr(response_debug, "debug_snapshot", None) is not None


def test_debug_snapshot_deterministic_across_calls():
    payload_v3 = _build_sample_payload_v3(model_name="gpt-stable")
    orchestrator_trace = {"trace": ["stable"]}
    eval_context = {"scores": {"pace": 0.9}}

    snap1 = build_debug_snapshot(
        payload_v3=payload_v3,
        orchestrator_trace=orchestrator_trace,
        eval_context=eval_context,
        worldbook_context=payload_v3.worldbook_context,
    )
    snap2 = build_debug_snapshot(
        payload_v3=payload_v3,
        orchestrator_trace=orchestrator_trace,
        eval_context=eval_context,
        worldbook_context=payload_v3.worldbook_context,
    )

    def _strip_timestamp(snapshot: Dict[str, Any]) -> Dict[str, Any]:
        cleaned = deepcopy(snapshot)
        cleaned.get("metadata", {}).pop("timestamp", None)
        return cleaned

    assert _strip_timestamp(snap1) == _strip_timestamp(snap2)
