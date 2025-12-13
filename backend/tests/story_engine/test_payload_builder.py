from __future__ import annotations

from typing import Any, Dict, List, Optional, Sequence

import pytest

from app.schemas.rag import RagSearchHit
from app.schemas.story_engine import (
    CharacterContextBlock,
    ContextMergeSettings,
    MergedContext,
    RagContextBlock,
    StoryEngineGenerationSettings,
    StoryEnginePayload,
)
from app.schemas.worldbook import WorldbookContextResponse, WorldbookEntityBrief
from app.services.story_engine.context_merge_service import MergeInput
from app.services.story_engine.payload_builder import build_story_engine_payload


def _make_worldbook_character(
    entity_id: str,
    *,
    name: str,
    entity_type: str = "character",
    summary: Optional[str] = None,
    tags: Optional[List[str]] = None,
) -> WorldbookEntityBrief:
    return WorldbookEntityBrief(id=entity_id, type=entity_type, name=name, summary=summary, tags=tags or [])


def _make_rag_hit(doc_id: str, *, hybrid_score: float, content: str | None = None) -> RagSearchHit:
    return RagSearchHit(
        doc_id=doc_id,
        chunk_id=f"{doc_id}-chunk",
        content=content or f"content-{doc_id}",
        hybrid_score=hybrid_score,
        metadata={"source": "test"},
    )


def _make_generation_settings(**kwargs: Any) -> StoryEngineGenerationSettings:
    return StoryEngineGenerationSettings(**kwargs)


def test_build_story_engine_payload_basic_happy_path(monkeypatch: pytest.MonkeyPatch) -> None:
    captured_inputs: List[MergeInput] = []

    def fake_merge_context(inputs: MergeInput) -> MergedContext:
        captured_inputs.append(inputs)
        return MergedContext(
            characters=[
                CharacterContextBlock(id=inputs.characters[0].id, name=inputs.characters[0].name),
            ],
            worldbook=[],
            story=None,
            rag=[RagContextBlock(doc_id=inputs.rag_snippets[0].doc_id, content=inputs.rag_snippets[0].content)],
            meta={"strategy_version": "test-v1"},
        )

    monkeypatch.setattr("app.services.story_engine.payload_builder.merge_context", fake_merge_context)

    world_context = WorldbookContextResponse(
        world_entities=[
            _make_worldbook_character("world-1", name="Realm", entity_type="world", summary="Ancient realm"),
        ],
        characters=[
            _make_worldbook_character("char-1", name="Hero", summary="The main hero", tags=["brave"]),
            _make_worldbook_character("char-2", name="Mentor", summary="Guides the hero"),
        ],
        items=[],
        events=[],
    )
    rag_hits = [
        _make_rag_hit("doc-1", hybrid_score=0.9),
        _make_rag_hit("doc-2", hybrid_score=0.5),
    ]
    generation_settings = _make_generation_settings(model="gpt-4", temperature=0.55, top_p=0.88)
    request_meta: Dict[str, Any] = {
        "request_id": "req-1",
        "style": "wuxia",
        "chapter_title": "The Beginning",
        "characters": [{"id": "meta-1", "name": "Meta Hero", "importance": 1.0}],
    }
    story_context = {"title": "Pilot Chapter", "summary": "Setup the world and hero."}
    merge_settings = ContextMergeSettings(
        rag_top_n=2,
        max_characters=1,
        max_worldbook_entities=5,
        strategy_version="test-v1",
    )

    payload = build_story_engine_payload(
        project_id="proj-1",
        novel_id="novel-1",
        chapter_id="chap-1",
        request_meta=request_meta,
        world_context=world_context,
        rag_hits=rag_hits,
        generation_settings=generation_settings,
        story_context=story_context,
        merge_settings=merge_settings,
    )

    assert isinstance(payload, StoryEnginePayload)
    assert payload.meta.project_id == "proj-1"
    assert payload.meta.novel_id == "novel-1"
    assert payload.meta.chapter_id == "chap-1"

    assert len(payload.character_team) == 3
    assert payload.character_team[0].id == "meta-1"
    assert payload.character_team[0].name == "Meta Hero"
    assert {stub.id for stub in payload.character_team} >= {"char-1", "char-2"}

    assert len(payload.rag_snippets) == len(rag_hits)
    assert payload.rag_snippets[0].doc_id == rag_hits[0].doc_id
    assert payload.rag_snippets[1].hybrid_score == rag_hits[1].hybrid_score

    assert payload.merged_context_text is not None
    assert "Realm" in payload.merged_context_text
    assert "Hero" in payload.merged_context_text

    assert payload.merged_context is not None
    assert payload.merged_context.meta is not None
    assert payload.merged_context.meta["strategy_version"] == "test-v1"
    assert captured_inputs and captured_inputs[0].settings == merge_settings
    assert payload.generation_settings.model == generation_settings.model
    assert payload.generation_settings.temperature == pytest.approx(generation_settings.temperature)
    assert payload.generation_settings.top_p == pytest.approx(generation_settings.top_p)


def test_build_story_engine_payload_handles_empty_rag_hits(monkeypatch: pytest.MonkeyPatch) -> None:
    calls: List[MergeInput] = []

    def fake_merge_context(inputs: MergeInput) -> MergedContext:
        calls.append(inputs)
        assert inputs.rag_snippets == []
        return MergedContext(characters=[], worldbook=[], story=None, rag=[], meta={"called": True})

    monkeypatch.setattr("app.services.story_engine.payload_builder.merge_context", fake_merge_context)

    payload = build_story_engine_payload(
        project_id="proj-2",
        novel_id=None,
        chapter_id=None,
        request_meta=None,
        world_context=WorldbookContextResponse(),
        rag_hits=None,
        generation_settings=_make_generation_settings(),
        story_context=None,
        merge_settings=None,
    )

    assert payload.rag_snippets == []
    assert len(calls) == 1
    assert payload.merged_context is not None
    assert payload.merged_context.rag == []


def test_build_story_engine_payload_passes_story_context_into_merge(monkeypatch: pytest.MonkeyPatch) -> None:
    received_story_contexts: List[Optional[Dict[str, Any]]] = []

    def fake_merge_context(inputs: MergeInput) -> MergedContext:
        received_story_contexts.append(inputs.story_context)
        return MergedContext(characters=[], worldbook=[], story=None, rag=[], meta=None)

    monkeypatch.setattr("app.services.story_engine.payload_builder.merge_context", fake_merge_context)

    build_story_engine_payload(
        project_id="proj-3",
        novel_id=None,
        chapter_id="chap-ctx",
        request_meta={"chapter_title": "Meta Title"},
        world_context=WorldbookContextResponse(),
        rag_hits=[],
        generation_settings=_make_generation_settings(),
        story_context={"summary": "Story summary"},
        merge_settings=None,
    )

    build_story_engine_payload(
        project_id="proj-3",
        novel_id=None,
        chapter_id=None,
        request_meta=None,
        world_context=WorldbookContextResponse(),
        rag_hits=[],
        generation_settings=_make_generation_settings(),
        story_context=None,
        merge_settings=None,
    )

    assert len(received_story_contexts) == 2
    assert received_story_contexts[0] is not None
    assert received_story_contexts[0].get("summary") == "Story summary"
    assert received_story_contexts[0].get("chapter_title") == "Meta Title"
    assert received_story_contexts[0].get("chapter_id") == "chap-ctx"
    assert received_story_contexts[1] == {}


def test_build_story_engine_payload_passes_merge_settings_into_merge(monkeypatch: pytest.MonkeyPatch) -> None:
    received_settings: List[ContextMergeSettings] = []

    def fake_merge_context(inputs: MergeInput) -> MergedContext:
        received_settings.append(inputs.settings)
        return MergedContext(characters=[], worldbook=[], story=None, rag=[], meta=inputs.settings.model_dump())

    monkeypatch.setattr("app.services.story_engine.payload_builder.merge_context", fake_merge_context)

    merge_settings = ContextMergeSettings(
        rag_top_n=7,
        max_characters=3,
        max_worldbook_entities=9,
        strategy_version="payload-test",
    )

    payload = build_story_engine_payload(
        project_id="proj-4",
        novel_id=None,
        chapter_id=None,
        request_meta=None,
        world_context=WorldbookContextResponse(),
        rag_hits=[],
        generation_settings=_make_generation_settings(),
        story_context=None,
        merge_settings=merge_settings,
    )

    assert len(received_settings) == 1
    assert received_settings[0] == merge_settings
    assert payload.merged_context is not None
    assert payload.merged_context.meta is not None
    assert payload.merged_context.meta["strategy_version"] == "payload-test"
    assert payload.merged_context.meta["rag_top_n"] == 7
    assert payload.merged_context.meta["max_characters"] == 3
    assert payload.merged_context.meta["max_worldbook_entities"] == 9


def test_build_story_engine_payload_builds_character_team_from_world_context(monkeypatch: pytest.MonkeyPatch) -> None:
    def fake_merge_context(inputs: MergeInput) -> MergedContext:
        return MergedContext(characters=[], worldbook=[], story=None, rag=[], meta=None)

    monkeypatch.setattr("app.services.story_engine.payload_builder.merge_context", fake_merge_context)

    request_meta = {
        "characters": [
            {"id": "meta-1", "name": "Meta Lead", "role": "lead"},
            {"id": "shared", "name": "Dup", "importance": 0.8},
        ]
    }
    world_context = WorldbookContextResponse(
        characters=[
            _make_worldbook_character("shared", name="World Dup", tags=["existing"]),
            _make_worldbook_character("world-2", name="Companion", tags=[]),
        ]
    )

    payload = build_story_engine_payload(
        project_id="proj-5",
        novel_id=None,
        chapter_id=None,
        request_meta=request_meta,
        world_context=world_context,
        rag_hits=[],
        generation_settings=_make_generation_settings(),
        story_context=None,
        merge_settings=None,
    )

    assert [stub.id for stub in payload.character_team] == ["meta-1", "shared", "world-2"]
    assert payload.character_team[0].name == "Meta Lead"
    assert payload.character_team[1].name == "Dup"
    assert payload.character_team[1].importance == 0.8
    assert payload.character_team[2].name == "Companion"
