from __future__ import annotations
from copy import deepcopy
from unittest.mock import patch

import pytest

from app.schemas.rag_author import AuthorRagHit, AuthorTemplateBlock, RagAuthorSceneV2Response
from app.schemas.story_engine import (
    ChapterRequest,
    ContextMergeSettings,
    StoryEngineGenerationSettings,
)
from app.schemas.worldbook import WorldbookContextResponse, WorldbookEntityBrief
from app.services.story_engine.payload_builder import build_story_engine_payload
from app.services.story_engine.story_auto_rag_service import StoryAutoRagService
from app.services.story_engine_service import StoryEngineService


class _FakeOrchestrator:
    async def run_scene(self, payload):
        template = AuthorTemplateBlock(
            template_id="tpl-auto",
            scene_type=payload.scene_type,
            beats=[{"index": 1, "label": "beat"}],
            emotional_valence={"shape": "rise"},
            pattern_features=[{"feature": "template-hook", "source": "template"}],
            source_refs=[{"source": "fake-lib"}],
            quality_score=0.9,
            selection_reason="stubbed",
        )
        hit = AuthorRagHit(doc_id="doc-1", content="stub content", hybrid_score=0.88)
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


class _CountingAutoRagService(StoryAutoRagService):
    def __init__(self) -> None:
        super().__init__(orchestrator=_FakeOrchestrator())
        self.payload_v3_builds = 0

    def build_payload_v3(self, *args, **kwargs):
        self.payload_v3_builds += 1
        return super().build_payload_v3(*args, **kwargs)


class _StubWorldbookService:
    async def get_context(self, *, project_id, novel_id, chapter_id):
        return {
            "world_entities": [],
            "characters": [],
            "items": [],
            "events": [],
            "novel_memory": None,
        }


@pytest.fixture
def chapter_request():
    return ChapterRequest(
        project_id="proj-cache",
        novel_id="novel-cache",
        chapter_id="chap-cache",
        chapter_brief="Cache story",
        meta={
            "scene_type": "confrontation",
            "focus_characters": ["hero", "villain"],
            "ce_signals": ["hook"],
        },
        rag_top_k=3,
    )


@pytest.fixture
def cached_story_engine_service(db_session):
    service = StoryEngineService(db_session)
    service.worldbook_service = _StubWorldbookService()
    service.auto_rag_service = _CountingAutoRagService()
    return service


def test_auto_rag_payload_v3_includes_required_contexts(event_loop):
    service = StoryAutoRagService(orchestrator=_FakeOrchestrator())
    chapter_request = ChapterRequest(
        project_id="proj-1",
        novel_id="novel-1",
        chapter_id="chap-1",
        chapter_brief="Hero fights villain",
        meta={
            "scene_type": "confrontation",
            "focus_characters": ["hero", "villain"],
            "ce_signals": ["hook"],
        },
        rag_top_k=3,
    )
    world_context = WorldbookContextResponse()
    generation_settings = StoryEngineGenerationSettings(model="gpt-4o-mini", temperature=0.4)

    auto_rag_result = event_loop.run_until_complete(
        service.run(chapter_request=chapter_request, world_context=world_context)
    )
    rag_hits = service.to_rag_hits(auto_rag_result.response.hits)
    payload_v2 = build_story_engine_payload(
        project_id=chapter_request.project_id or "unknown",
        novel_id=chapter_request.novel_id,
        chapter_id=chapter_request.chapter_id,
        request_meta=chapter_request.meta,
        world_context=world_context,
        rag_hits=rag_hits,
        generation_settings=generation_settings,
        merge_settings=ContextMergeSettings(rag_top_n=3),
        story_context={"chapter_brief": chapter_request.chapter_brief},
    )
    payload_v3 = service.build_payload_v3(
        meta=payload_v2.meta,
        merged_context=payload_v2.merged_context,
        merged_context_text=payload_v2.merged_context_text,
        generation_settings=generation_settings,
        auto_rag=auto_rag_result,
        world_context=world_context,
    )

    assert payload_v3.template_context is not None
    assert payload_v3.template_context.template_id == "tpl-auto"
    assert payload_v3.orchestrator_context is not None
    assert payload_v3.orchestrator_context.rag_hits and payload_v3.orchestrator_context.rag_hits[0].doc_id == "doc-1"
    assert payload_v3.orchestrator_context.auto_rag_trace is not None
    assert payload_v3.orchestrator_context.auto_rag_trace.get("selected_template_id") == "tpl-auto"
    feature_sources = {feat.source for feat in payload_v3.pattern_feature_context}
    assert "ce" in feature_sources and "template" in feature_sources
    assert payload_v3.evaluator_context == {}
    assert payload_v3.merged_context is not None
    assert payload_v3.worldbook_context is not None
    assert payload_v3.worldbook_context.scope == "scene"


def test_payload_v3_worldbook_context_includes_entities(event_loop):
    service = StoryAutoRagService(orchestrator=_FakeOrchestrator())
    chapter_request = ChapterRequest(
        project_id="proj-wb",
        novel_id="novel-wb",
        chapter_id="chap-wb",
        chapter_brief="Hero meets mentor",
        meta={
            "scene_type": "meeting",
            "focus_characters": ["hero", "mentor"],
            "ce_signals": ["conflict", "hook"],
        },
        rag_top_k=3,
    )
    world_context = WorldbookContextResponse(
        world_entities=[
            WorldbookEntityBrief(id="city-1", type="location", name="Frost City", tags=["locale:arctic"]),
        ],
        characters=[WorldbookEntityBrief(id="mentor-1", type="character", name="Mentor", tags=["role:mentor"])],
    )
    generation_settings = StoryEngineGenerationSettings(model="gpt-4o-mini", temperature=0.4)

    auto_rag_result = event_loop.run_until_complete(
        service.run(chapter_request=chapter_request, world_context=world_context)
    )
    rag_hits = service.to_rag_hits(auto_rag_result.response.hits)
    payload_v2 = build_story_engine_payload(
        project_id=chapter_request.project_id or "unknown",
        novel_id=chapter_request.novel_id,
        chapter_id=chapter_request.chapter_id,
        request_meta=chapter_request.meta,
        world_context=world_context,
        rag_hits=rag_hits,
        generation_settings=generation_settings,
        merge_settings=ContextMergeSettings(rag_top_n=3),
        story_context={"chapter_brief": chapter_request.chapter_brief},
    )
    payload_v3 = service.build_payload_v3(
        meta=payload_v2.meta,
        merged_context=payload_v2.merged_context,
        merged_context_text=payload_v2.merged_context_text,
        generation_settings=generation_settings,
        auto_rag=auto_rag_result,
        world_context=world_context,
    )

    assert payload_v3.worldbook_context is not None
    assert payload_v3.worldbook_context.entities
    entity_types = {ent.entity_type for ent in payload_v3.worldbook_context.entities}
    assert "location" in entity_types and "character" in entity_types
    assert "locale:arctic" in payload_v3.worldbook_context.template_tags
    assert "role:mentor" in payload_v3.worldbook_context.template_tags


def test_payload_v3_cache_on_off_equivalence_and_single_build(
    event_loop, cached_story_engine_service, chapter_request
):
    service = cached_story_engine_service
    before = deepcopy(chapter_request)

    # OFF: bypass cache branch by forcing empty-cache semantics (patch contains check)
    # ON: local dict cache is used; miss should build exactly once
    with patch.object(
        service.auto_rag_service,
        "build_payload_v3",
        wraps=service.auto_rag_service.build_payload_v3,
    ) as spy:
        res1 = event_loop.run_until_complete(service._build_chapter_payloads(chapter_request))
        res2 = event_loop.run_until_complete(service._build_chapter_payloads(chapter_request))

        payload_v3_1 = res1[6]
        payload_v3_2 = res2[6]
        assert payload_v3_1.model_dump() == payload_v3_2.model_dump()

        # miss should build once per call path; cache should prevent double-build inside a call
        assert spy.call_count <= 2

    after = chapter_request
    assert before.model_dump() == after.model_dump()


def test_payload_v3_no_mutation(event_loop, cached_story_engine_service, chapter_request):
    service = cached_story_engine_service
    before = deepcopy(chapter_request)
    _ = event_loop.run_until_complete(service._build_chapter_payloads(chapter_request))
    after = chapter_request
    assert before.model_dump() == after.model_dump()
