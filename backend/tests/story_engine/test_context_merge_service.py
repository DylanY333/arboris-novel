import pytest

from app.schemas.story_engine import (
    ContextMergeSettings,
    StoryEngineCharacterStub,
    StoryEngineRagSnippet,
)
from app.schemas.worldbook import WorldbookEntityBrief
from app.services.story_engine.context_merge_service import MergeInput, merge_context


def _make_char(char_id: str, *, importance: float | None, name: str) -> StoryEngineCharacterStub:
    return StoryEngineCharacterStub(id=char_id, name=name, importance=importance)


def _make_snippet(doc_id: str, *, hybrid_score: float) -> StoryEngineRagSnippet:
    return StoryEngineRagSnippet(
        doc_id=doc_id,
        chunk_id=f"{doc_id}-chunk",
        content=f"content-{doc_id}",
        hybrid_score=hybrid_score,
    )


def _make_worldbook_entity(
    entity_id: str,
    *,
    name: str,
    entity_type: str,
    summary: str | None = None,
    tags: list[str] | None = None,
) -> WorldbookEntityBrief:
    return WorldbookEntityBrief(id=entity_id, type=entity_type, name=name, summary=summary, tags=tags or [])


def test_merge_characters_sorts_by_importance_and_respects_max_characters():
    """Characters are ordered by importance descending and truncated by max_characters."""
    characters = [
        _make_char("c-low", importance=0.1, name="Low"),
        _make_char("c-high", importance=0.9, name="High"),
        _make_char("c-none", importance=None, name="None"),
        _make_char("c-mid", importance=0.5, name="Mid"),
    ]
    settings = ContextMergeSettings(max_characters=2)

    merged = merge_context(MergeInput(characters=characters, settings=settings))

    assert len(merged.characters) == 2
    assert [char.name for char in merged.characters] == ["High", "Mid"]


def test_merge_characters_with_none_importance_preserves_original_order():
    """None importance falls back to input order when no scores are present."""
    characters = [
        _make_char("c1", importance=None, name="Char One"),
        _make_char("c2", importance=None, name="Char Two"),
        _make_char("c3", importance=None, name="Char Three"),
    ]
    settings = ContextMergeSettings(max_characters=None)

    merged = merge_context(MergeInput(characters=characters, settings=settings))

    assert len(merged.characters) == 3
    assert [char.name for char in merged.characters] == ["Char One", "Char Two", "Char Three"]


def test_merge_worldbook_entities_mapping_and_limit():
    """Worldbook entities map to context blocks, respect limits, and are sorted by type then name."""
    entities = [
        _make_worldbook_entity("1", name="Alpha", entity_type="character", summary="S1", tags=["t1"]),
        _make_worldbook_entity("2", name="Beta", entity_type="region", summary="S2"),
        _make_worldbook_entity("3", name="Gamma", entity_type="artifact", summary="S3"),
    ]
    settings = ContextMergeSettings(max_worldbook_entities=2)

    merged = merge_context(MergeInput(characters=[], worldbook_entities=entities, settings=settings))

    expected = sorted(entities[:2], key=lambda entity: (entity.type, entity.name))
    assert len(merged.worldbook) == 2
    for block, source in zip(merged.worldbook, expected, strict=True):
        assert block.id == str(source.id)
        assert block.name == source.name
        assert block.entity_type == source.type
        assert block.summary == source.summary
        if source.tags:
            assert block.tags == source.tags
        else:
            assert block.tags is None


def test_merge_worldbook_entities_handles_empty_input():
    """Empty or missing worldbook input yields an empty worldbook block list."""
    merged_none = merge_context(MergeInput(characters=[], worldbook_entities=None, settings=ContextMergeSettings()))
    merged_empty = merge_context(MergeInput(characters=[], worldbook_entities=[], settings=ContextMergeSettings()))

    assert merged_none.worldbook == []
    assert merged_empty.worldbook == []


def test_merge_rag_snippets_sorts_by_hybrid_score_and_trims_by_rag_top_n():
    """RAG snippets are sorted by hybrid_score and truncated by rag_top_n."""
    snippets = [
        _make_snippet("doc-a", hybrid_score=0.1),
        _make_snippet("doc-b", hybrid_score=0.9),
        _make_snippet("doc-c", hybrid_score=0.5),
    ]
    settings = ContextMergeSettings(rag_top_n=2)

    merged = merge_context(MergeInput(characters=[], rag_snippets=snippets, settings=settings))

    assert len(merged.rag) == 2
    assert [snippet.doc_id for snippet in merged.rag] == ["doc-b", "doc-c"]


def test_merge_rag_snippets_handles_empty_input():
    """Empty or missing rag snippets produce an empty rag list."""
    merged_none = merge_context(MergeInput(characters=[], rag_snippets=None, settings=ContextMergeSettings()))
    merged_empty = merge_context(MergeInput(characters=[], rag_snippets=[], settings=ContextMergeSettings()))

    assert merged_none.rag == []
    assert merged_empty.rag == []


def test_merge_story_context_builds_story_block_from_dict():
    """Story context dict is converted into a StoryContextBlock with meta payload preserved."""
    story_context = {
        "chapter_id": "chap-1",
        "outline_node_id": "outline-1",
        "title": "Chapter Title",
        "summary": "A quick recap.",
        "notes": "Scene notes.",
        "meta": {"scene_count": 3},
        "beats": 7,
    }

    merged = merge_context(MergeInput(characters=[], story_context=story_context, settings=ContextMergeSettings()))

    assert merged.story is not None
    assert merged.story.chapter_id == "chap-1"
    assert merged.story.outline_node_id == "outline-1"
    assert merged.story.title == "Chapter Title"
    assert merged.story.summary == "A quick recap."
    assert merged.story.notes == "Scene notes."
    assert merged.story.meta == {"meta": {"scene_count": 3}, "beats": 7}


def test_merge_story_context_returns_none_when_story_context_absent():
    """Missing story context leaves the story block unset."""
    merged = merge_context(MergeInput(characters=[], story_context=None, settings=ContextMergeSettings()))

    assert merged.story is None


def test_merge_meta_reflects_context_merge_settings():
    """Meta section mirrors ContextMergeSettings values used during merging."""
    settings = ContextMergeSettings(
        strategy_version="test-v1",
        rag_top_n=7,
        max_characters=4,
        max_worldbook_entities=10,
    )

    merged = merge_context(MergeInput(characters=[], settings=settings))

    assert merged.meta is not None
    assert merged.meta["strategy_version"] == "test-v1"
    assert merged.meta["rag_top_n"] == 7
    assert merged.meta["max_characters"] == 4
    assert merged.meta["max_worldbook_entities"] == 10
    assert merged.meta["group_worldbook_by_type"] is True
