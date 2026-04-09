from __future__ import annotations

import asyncio
from copy import deepcopy
from datetime import datetime
from types import SimpleNamespace
from typing import Any, Dict, Optional

import pytest

from app.schemas.rag_author import AuthorRagHit, AuthorTemplateBlock, RagAuthorSceneV2Response
from app.schemas.story_engine import ChapterRequest
from app.services.prompt_engine.e2e_full_loop_v1 import run_full_loop
from app.services.prompt_engine.revision_to_nextgen_loop_v1 import run_revision_to_nextgen_loop
from app.services.story_engine.story_auto_rag_service import StoryAutoRagService
from app.services.story_engine_service import StoryEngineService


class _FakeOrchestrator:
    def __init__(self) -> None:
        self.seen_payload: Optional[Any] = None

    async def run_scene(self, payload):
        self.seen_payload = payload
        template = AuthorTemplateBlock(
            template_id="tpl-p8",
            scene_type=payload.scene_type,
            beats=[{"index": 1, "label": "beat-1"}],
            emotional_valence={"shape": "rise"},
            pattern_features=[{"feature": "template-hook"}],
            source_refs=[{"source": "fake-lib"}],
            quality_score=0.95,
            selection_reason="fake-template",
        )
        hit = AuthorRagHit(doc_id="doc-p8", content="pipeline hit", hybrid_score=0.91)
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
        return "generated from revision loop", {"tokens": 10}


def _build_story_service() -> StoryEngineService:
    service = StoryEngineService(None)
    service.worldbook_service = _StubWorldbookService()
    service.llm_service = _StubLLMService()
    service.auto_rag_service = StoryAutoRagService(orchestrator=_FakeOrchestrator())
    return service


def _build_snapshot() -> dict:
    return run_full_loop(
        payload_v3={
            "template_context": {"title": "Chapter 1"},
            "orchestrator_context": {"chapter_id": 1},
            "evaluator_context": {
                "score": 0.72,
                "summary": "pace stable",
                "revision_suggestions": ["tighten opening", "raise tension"],
                "evaluator_hints": ["clarify motive"],
            },
        }
    )


def _build_chapter_request() -> ChapterRequest:
    return ChapterRequest(
        project_id="proj-p8",
        novel_id="novel-p8",
        chapter_id="chap-p8",
        chapter_brief="A duel begins",
        meta={
            "scene_type": "confrontation",
            "focus_characters": ["hero", "villain"],
            "ce_signals": ["hook"],
        },
        rag_top_k=3,
    )


def test_revision_to_nextgen_loop_proves_single_closed_loop() -> None:
    snapshot = _build_snapshot()
    original_snapshot = deepcopy(snapshot)
    service = _build_story_service()

    out = asyncio.run(
        run_revision_to_nextgen_loop(
            snapshot=snapshot,
            chapter_request=_build_chapter_request(),
            story_service=service,
        )
    )

    assert out["snapshot"] == original_snapshot
    assert snapshot == original_snapshot
    assert snapshot["next_gen_seed"]["enabled"] is False

    decision = out["revision_decision_v1"]
    assert decision["snapshot_id"] == snapshot["snapshot_id"]
    assert decision["evaluation_hash"] == snapshot["meta"]["evaluation_hash"]
    assert decision["issues"] == ["tighten opening", "raise tension"]
    assert decision["actions"] == ["clarify motive"]
    assert decision["priority"] == "P1"
    assert decision["rewrite_blocks"] == ["tighten opening", "raise tension"]
    assert decision["next_gen_strategy"] == "partial_regen"

    payload_next = out["payload_v3_next"]
    assert payload_next["generation_mode"] == "revision_driven"
    assert payload_next["revision_context"]["decision_id"] == decision["decision_id"]
    assert "template_context" in payload_next
    assert "orchestrator_context" in payload_next
    assert "evaluator_context" in payload_next

    next_generation = out["next_generation_result"]
    assert next_generation["chapter_id"] == "chap-p8"
    assert next_generation["generation_mode"] == "revision_driven"
    assert next_generation["llm_fallback"] is False
    assert next_generation["revision_decision_id"] == decision["decision_id"]
    assert next_generation["payload_v3"]["generation_mode"] == "revision_driven"
    assert next_generation["payload_v3"]["revision_context"]["decision_id"] == decision["decision_id"]
    assert next_generation["llm_payload_preview"]["payload_v3"]["revision_context"]["decision_id"] == decision["decision_id"]
    assert "REVISION_CONTEXT" in next_generation["user_prompt"]
    assert decision["decision_id"] in next_generation["user_prompt"]

    proof = out["loop_proof_v1"]
    assert proof["snapshot_id"] == snapshot["snapshot_id"]
    assert proof["evaluation_hash"] == snapshot["meta"]["evaluation_hash"]
    assert proof["revision_decision_id"] == decision["decision_id"]
    assert proof["loop_closed"] is True


def test_revision_to_nextgen_loop_fails_closed_when_evaluator_context_missing() -> None:
    snapshot = _build_snapshot()
    del snapshot["payload_v3"]["evaluator_context"]

    with pytest.raises(RuntimeError, match="snapshot_source_truth_unproven"):
        asyncio.run(
            run_revision_to_nextgen_loop(
                snapshot=snapshot,
                chapter_request=_build_chapter_request(),
                story_service=_build_story_service(),
            )
        )


def test_revision_to_nextgen_loop_fails_closed_when_evaluation_preview_missing() -> None:
    snapshot = _build_snapshot()
    del snapshot["rendered"]["evaluation_preview"]

    with pytest.raises(RuntimeError, match="snapshot_source_truth_unproven"):
        asyncio.run(
            run_revision_to_nextgen_loop(
                snapshot=snapshot,
                chapter_request=_build_chapter_request(),
                story_service=_build_story_service(),
            )
        )


def test_revision_to_nextgen_loop_fails_closed_when_snapshot_sources_mismatch() -> None:
    snapshot = _build_snapshot()
    snapshot["rendered"]["evaluation_preview"] = {
        "score": 0.72,
        "revision_suggestions": ["different"],
        "evaluator_hints": ["clarify motive"],
    }

    with pytest.raises(RuntimeError, match="snapshot_source_truth_unproven"):
        asyncio.run(
            run_revision_to_nextgen_loop(
                snapshot=snapshot,
                chapter_request=_build_chapter_request(),
                story_service=_build_story_service(),
            )
        )


class _MissingRevisionContextService:
    async def generate_chapter(self, payload: ChapterRequest):
        return SimpleNamespace(
            chapter_id=payload.chapter_id or "chap-p8",
            text="generated",
            payload_v3={"generation_mode": "revision_driven"},
            meta={"llm_fallback": False, "llm_payload_preview": {"payload_v3": {"generation_mode": "revision_driven"}}},
            payload_debug={"user_prompt": "REVISION_CONTEXT"},
            created_at=datetime.utcnow(),
        )


def test_revision_to_nextgen_loop_fails_closed_when_revision_context_missing_in_generated_payload() -> None:
    with pytest.raises(RuntimeError, match="revision_context_missing_in_next_generation"):
        asyncio.run(
            run_revision_to_nextgen_loop(
                snapshot=_build_snapshot(),
                chapter_request=_build_chapter_request(),
                story_service=_MissingRevisionContextService(),
            )
        )


class _WrongGenerationModeService:
    async def generate_chapter(self, payload: ChapterRequest):
        decision_id = payload.meta["revision_context"]["decision_id"]
        payload_v3 = {
            "generation_mode": "normal",
            "revision_context": {"decision_id": decision_id},
        }
        return SimpleNamespace(
            chapter_id=payload.chapter_id or "chap-p8",
            text="generated",
            payload_v3=payload_v3,
            meta={"llm_fallback": False, "llm_payload_preview": {"payload_v3": payload_v3}},
            payload_debug={"user_prompt": "REVISION_CONTEXT"},
            created_at=datetime.utcnow(),
        )


def test_revision_to_nextgen_loop_fails_closed_when_generation_mode_is_wrong() -> None:
    with pytest.raises(RuntimeError, match="invalid_next_generation_mode"):
        asyncio.run(
            run_revision_to_nextgen_loop(
                snapshot=_build_snapshot(),
                chapter_request=_build_chapter_request(),
                story_service=_WrongGenerationModeService(),
            )
        )
