from __future__ import annotations

import asyncio
from typing import Any, Dict, Optional

from app.schemas.rag_author import AuthorRagHit, AuthorTemplateBlock, RagAuthorSceneV2Response
from app.schemas.story_engine import ChapterRequest
from app.services.story_engine_service import StoryEngineService
from app.services.story_engine.story_auto_rag_service import StoryAutoRagService


class _FakeOrchestrator:
    def __init__(self) -> None:
        self.seen_payload: Optional[Any] = None

    async def run_scene(self, payload):
        self.seen_payload = payload
        template = AuthorTemplateBlock(
            template_id="tpl-pipeline",
            scene_type=payload.scene_type,
            beats=[{"index": 1, "label": "beat-1"}],
            emotional_valence={"shape": "rise"},
            pattern_features=[{"feature": "template-hook"}],
            source_refs=[{"source": "fake-lib"}],
            quality_score=0.95,
            selection_reason="fake-template",
        )
        hit = AuthorRagHit(doc_id="doc-pipeline", content="pipeline hit", hybrid_score=0.91)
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


def test_story_engine_service_auto_rag_pipeline():
    service = StoryEngineService(None)
    service.worldbook_service = _StubWorldbookService()
    service.llm_service = _StubLLMService()

    fake_orchestrator = _FakeOrchestrator()
    service.auto_rag_service = StoryAutoRagService(orchestrator=fake_orchestrator)

    payload = ChapterRequest(
        project_id="proj-pipeline",
        novel_id="novel-pipeline",
        chapter_id="chap-pipeline",
        chapter_brief="A duel begins",
        meta={
            "scene_type": "confrontation",
            "focus_characters": ["hero", "villain"],
            "ce_signals": ["hook"],
        },
        rag_top_k=3,
    )

    response = asyncio.run(service.generate_chapter(payload))

    assert response.payload_v2 is not None
    assert response.payload_v2.rag_snippets
    assert response.payload_v2.rag_snippets[0].doc_id == "doc-pipeline"

    assert response.rag_hits and response.rag_hits[0].doc_id == "doc-pipeline"

    assert response.payload_v3 is not None
    assert response.payload_v3.template_context is not None
    assert response.payload_v3.template_context.template_id == "tpl-pipeline"
    assert response.payload_v3.orchestrator_context is not None
    assert response.payload_v3.orchestrator_context.rag_hits
    assert response.payload_v3.orchestrator_context.auto_rag_trace is not None

    feature_sources = {feat.source for feat in response.payload_v3.pattern_feature_context}
    assert "ce" in feature_sources
    assert "template" in feature_sources
    assert response.payload_v3.worldbook_context is not None
    assert response.payload_v3.evaluator_context == {}

    llm_preview = response.meta.get("llm_payload_preview") or {}
    assert llm_preview.get("payload_v3") is not None
    assert llm_preview.get("context", {}).get("payload_v3", {}).get("worldbook_context") is not None
    assert llm_preview.get("context", {}).get("compat_v2", {}).get("rag_snippets")
