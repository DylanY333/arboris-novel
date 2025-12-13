from __future__ import annotations

from app.services.ingest.decomp_to_rag_adapter import adapt_decomposition_output


def test_short_story_segments_map_one_to_one_and_preserve_order() -> None:
    decomp_json = {
        "metadata": {"source_uri": "/tmp/short.txt", "novel_id": "novel-1"},
        "segments": [
            {
                "id": "seg-1",
                "chapter_id": "ch-1",
                "scene_id": "ch-1-sc1",
                "text": "Opening paragraph",
                "start_offset": 0,
                "end_offset": 18,
            },
            {
                "id": "seg-2",
                "chapter_id": "ch-1",
                "scene_id": "ch-1-sc2",
                "text": "Follow-up paragraph",
                "start_offset": 19,
                "end_offset": 40,
            },
        ],
    }

    chunks = adapt_decomposition_output(decomp_json)

    assert len(chunks) == 2
    assert [chunk.chunk_index for chunk in chunks] == [0, 1]
    assert [chunk.text for chunk in chunks] == ["Opening paragraph", "Follow-up paragraph"]

    first = chunks[0]
    assert first.chunk_id == "seg-1"
    assert first.metadata.source_path == "/tmp/short.txt"
    assert first.metadata.extra["chapter_id"] == "ch-1"
    assert first.metadata.extra["scene_id"] == "ch-1-sc1"
    assert first.metadata.extra["segment_id"] == "seg-1"
    assert first.metadata.extra["lineage"]["start_offset"] == 0
    assert first.metadata.extra["lineage"]["end_offset"] == 18
    assert first.metadata.extra["lineage"]["source_path"] == "/tmp/short.txt"


def test_dialogue_dense_segments_keep_order_and_metadata() -> None:
    decomp_json = {
        "metadata": {"source_uri": "/tmp/dialogue.txt"},
        "segments": [
            {
                "id": "seg-a",
                "chapter_id": "ch-1",
                "scene_id": "ch-1-sc1",
                "text": "\"Hi.\"",
                "start_offset": 0,
                "end_offset": 5,
            },
            {
                "id": "seg-b",
                "chapter_id": "ch-1",
                "scene_id": "ch-1-sc1",
                "text": "\"Hey.\"",
                "start_offset": 6,
                "end_offset": 11,
            },
            {
                "id": "seg-c",
                "chapter_id": "ch-1",
                "scene_id": "ch-1-sc1",
                "text": "Stage direction",
                "start_offset": 12,
                "end_offset": 27,
            },
        ],
    }

    chunks = adapt_decomposition_output(decomp_json)

    assert [chunk.id for chunk in chunks] == ["seg-a", "seg-b", "seg-c"]
    assert [chunk.chunk_index for chunk in chunks] == [0, 1, 2]
    for idx, chunk in enumerate(chunks):
        assert chunk.chunk_index == idx
        assert chunk.metadata.extra["lineage"]["scene_id"] == "ch-1-sc1"
        assert chunk.metadata.extra["lineage"]["chapter_id"] == "ch-1"
        assert chunk.metadata.extra["lineage"]["segment_id"] == chunk.id
        assert chunk.metadata.extra["lineage"]["source_path"] == "/tmp/dialogue.txt"


def test_no_chapter_title_still_emits_lineage_and_ids() -> None:
    decomp_json = {
        "metadata": {"source_path": "/tmp/no-title.txt"},
        "segments": [
            {
                "id": "seg-1",
                "chapter_id": "ch-1",
                "scene_id": "ch-1-sc1",
                "text": "Lone scene without title",
                "start_offset": 100,
                "end_offset": 125,
                "lineage": {"paragraph_span": [3, 4]},
            }
        ],
    }

    chunks = adapt_decomposition_output(decomp_json)

    assert len(chunks) == 1
    chunk = chunks[0]
    assert chunk.chunk_index == 0
    assert chunk.metadata.source_path == "/tmp/no-title.txt"
    assert chunk.metadata.extra["chapter_id"] == "ch-1"
    assert chunk.metadata.extra["scene_id"] == "ch-1-sc1"
    assert chunk.metadata.extra["segment_id"] == "seg-1"
    lineage = chunk.metadata.extra["lineage"]
    assert lineage["start_offset"] == 100
    assert lineage["end_offset"] == 125
    assert lineage["paragraph_span"] == [3, 4]
    assert lineage["source_path"] == "/tmp/no-title.txt"
