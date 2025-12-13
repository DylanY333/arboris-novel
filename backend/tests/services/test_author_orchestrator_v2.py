from __future__ import annotations

import asyncio

from app.schemas.rag_author import (
    AuthorRagHit,
    AuthorSceneRagResult,
    AuthorTemplateBlock,
    RagAuthorSceneV2Request,
)
from app.services.rag.author_orchestrator_v2 import (
    AuthorOrchestratorV2Service,
    TemplateLibraryClient,
)


class _StubRagOrchestrator:
    async def run_scene(self, payload):
        hit = AuthorRagHit(doc_id="doc-1", content="stub hit", hybrid_score=0.9)
        return AuthorSceneRagResult(
            project_id=payload.project_id,
            novel_id=payload.novel_id,
            chapter_id=payload.chapter_id,
            scene_type=payload.scene_type,
            query_plan=[{"label": "stub"}],
            raw_hits=[hit],
            groups=[],
        )


class _StubTemplateLibrary(TemplateLibraryClient):
    def __init__(self, template: AuthorTemplateBlock) -> None:
        self.template = template

    async def fetch_templates(self, *, scene_type, pattern_features=None):
        return [self.template]


class _EmptyTemplateLibrary(TemplateLibraryClient):
    async def fetch_templates(self, *, scene_type, pattern_features=None):
        return []


class _MultiHitRagOrchestrator:
    def __init__(self) -> None:
        self.hits = [
            AuthorRagHit(doc_id="doc-1", content="a", hybrid_score=0.5),
            AuthorRagHit(doc_id="doc-2", content="b", hybrid_score=0.4),
        ]

    async def run_scene(self, payload):
        return AuthorSceneRagResult(
            project_id=payload.project_id,
            novel_id=payload.novel_id,
            chapter_id=payload.chapter_id,
            scene_type=payload.scene_type,
            query_plan=[{"label": "multi"}],
            raw_hits=self.hits,
            groups=[],
        )


def test_orchestrator_v2_returns_template_and_hits():
    template = AuthorTemplateBlock(
        template_id="tpl-1",
        scene_type="reveal",
        beats=[{"index": 1, "label": "beat"}],
        emotional_valence={"shape": "rise"},
        pattern_features=[{"feature": "twist"}],
        source_refs=[{"source": "lib"}],
        quality_score=0.8,
        selection_reason="library",
    )
    service = AuthorOrchestratorV2Service(
        rag_orchestrator=_StubRagOrchestrator(),
        template_library=_StubTemplateLibrary(template),
    )
    payload = RagAuthorSceneV2Request(
        project_id="proj-1",
        novel_id="novel-1",
        chapter_id="ch-1",
        scene_type="reveal",
        tone="serious",
        pattern_features=["reversal"],
        outline_node_brief="hero discovers truth",
    )

    result = asyncio.run(service.run_scene(payload))

    assert result.template
    assert result.template.template_id == "tpl-1"
    assert any(f.get("feature") == "reversal" for f in result.template.pattern_features)
    assert result.hits and result.hits[0].doc_id == "doc-1"
    assert result.query_plan and result.query_plan[0]["label"] == "stub"
    assert result.pattern_features == ["reversal"]


def test_orchestrator_v2_builds_fallback_and_trims_hits():
    service = AuthorOrchestratorV2Service(
        rag_orchestrator=_MultiHitRagOrchestrator(),
        template_library=_EmptyTemplateLibrary(),
    )
    payload = RagAuthorSceneV2Request(
        project_id="proj-2",
        scene_type="confrontation",
        max_results=1,
        pattern_features=["hook"],
        ce_metadata={"source": "ce"},
    )

    result = asyncio.run(service.run_scene(payload))

    assert result.template
    assert result.template.selection_reason == "fallback_template"
    assert result.template.scene_type == "confrontation"
    assert result.template.pattern_features
    assert result.hits and len(result.hits) == 1
    assert result.ce_metadata == {"source": "ce"}
