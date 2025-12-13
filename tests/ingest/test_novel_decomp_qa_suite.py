from __future__ import annotations

import sys
from pathlib import Path
from typing import Dict, Iterable, List

GOLDEN_DIR = Path(__file__).parent / "golden_cases"
APP_ROOT = Path(__file__).resolve().parents[2] / "backend"
if str(APP_ROOT) not in sys.path:
    sys.path.append(str(APP_ROOT))

from app.services.ingest.novel_decomp_engine import decompose_novel


def _load_golden_text(name: str) -> str:
    return (GOLDEN_DIR / name).read_text(encoding="utf-8")


def _assert_spans_sequential(items: Iterable[Dict[str, object]]) -> None:
    spans: List[tuple[int, int]] = [
        (int(item["start_offset"]), int(item["end_offset"])) for item in items
    ]
    assert spans == sorted(spans, key=lambda span: span[0])
    assert all(start <= end for start, end in spans)
    assert all(spans[idx][1] <= spans[idx + 1][0] for idx in range(len(spans) - 1))


def _group_scenes_by_chapter(scenes: List[Dict[str, object]]) -> Dict[str, List[Dict[str, object]]]:
    grouped: Dict[str, List[Dict[str, object]]] = {}
    for scene in scenes:
        grouped.setdefault(str(scene["chapter_id"]), []).append(scene)
    return grouped


def _group_segments_by_scene(segments: List[Dict[str, object]]) -> Dict[str, List[Dict[str, object]]]:
    grouped: Dict[str, List[Dict[str, object]]] = {}
    for seg in segments:
        grouped.setdefault(str(seg["scene_id"]), []).append(seg)
    return grouped


def test_short_basic_chapter_and_scene_lineage():
    payload = decompose_novel(_load_golden_text("short_basic.txt"), novel_id="qa-short-basic")

    chapters = payload["chapters"]
    scenes = payload["scenes"]
    segments = payload["segments"]

    assert payload["metadata"]["chapter_count"] == len(chapters) >= 1
    assert chapters[0]["title"] == "Chapter One - Dawn Patrol"
    assert chapters[-1]["title"] == "Chapter Two - Ember Watch"

    scenes_by_chapter = _group_scenes_by_chapter(scenes)
    assert len(scenes) >= 1
    assert all(scene["chapter_id"] in {chapter["id"] for chapter in chapters} for scene in scenes)

    segments_by_scene = _group_segments_by_scene(segments)
    assert len(segments) >= 1
    for scene_id, scene_segments in segments_by_scene.items():
        assert len(scene_segments) >= 1

    _assert_spans_sequential(scenes)
    _assert_spans_sequential(segments)
    assert payload["metadata"]["segmentation_ok"] is True
    assert 0 < payload["metadata"]["coverage_ratio"] <= 1


def test_dialogue_heavy_scene_integrity_and_segments():
    payload = decompose_novel(_load_golden_text("dialogue_heavy.txt"))

    chapters = payload["chapters"]
    scenes = payload["scenes"]
    segments = payload["segments"]

    assert payload["metadata"]["chapter_count"] == len(chapters) >= 1
    assert len(scenes) >= 1
    assert len(segments) >= 1
    assert all(scene["chapter_id"] in {chapter["id"] for chapter in chapters} for scene in scenes)
    assert all(segment["scene_id"] in {scene["id"] for scene in scenes} for segment in segments)

    dialogue_lines = [
        "\"Are you sure this will work?\" he whispered.",
        "\"I ran the numbers twice,\" she replied. \"The portal will stay open.\"",
        "\"If it falters?\" he asked.",
        "\"Then we run,\" she said. \"Together.\"",
    ]
    segment_map = {seg["id"]: seg for seg in segments}
    scene_map = {scene["id"]: scene for scene in scenes}

    located = []
    for seg_id, seg in segment_map.items():
        if any(line in seg["text"] for line in dialogue_lines):
            located.append((seg_id, seg["scene_id"]))
    assert located, "Dialogue lines should appear in at least one segment"
    anchor_scene = located[0][1]
    assert all(scene_id == anchor_scene for _, scene_id in located)
    assert anchor_scene in scene_map
    assert scene_map[anchor_scene]["chapter_id"] in {chapter["id"] for chapter in chapters}
    _assert_spans_sequential(segments)


def test_messy_titles_still_drive_chapter_detection():
    payload = decompose_novel(_load_golden_text("messy_chapter_titles.txt"))

    chapters = payload["chapters"]
    scenes = payload["scenes"]
    segments = payload["segments"]

    assert payload["metadata"]["chapter_count"] == len(chapters) >= 2
    assert chapters[0]["title"] == "## 01 // The Frozen Gate"
    assert chapters[-1]["title"] == "CHAP III -- Dust & Echoes --"
    assert len(scenes) >= 1
    assert len(segments) >= 1
    assert all(scene["chapter_id"] in {chapter["id"] for chapter in chapters} for scene in scenes)
    assert all(segment["scene_id"] in {scene["id"] for scene in scenes} for segment in segments)
    _assert_spans_sequential(scenes)
    _assert_spans_sequential(segments)
    assert payload["metadata"]["segmentation_ok"] is True
    assert 0 < payload["metadata"]["coverage_ratio"] <= 1


def test_plain_text_enters_fallback_and_remains_ordered():
    payload = decompose_novel(_load_golden_text("no_title_plain_text.txt"))

    chapters = payload["chapters"]
    scenes = payload["scenes"]
    segments = payload["segments"]

    assert payload["metadata"]["chapter_count"] == len(chapters) >= 1
    assert chapters[0]["title"] is None
    assert len(scenes) >= 1
    assert len(segments) >= 1
    assert all(scene["chapter_id"] in {chapter["id"] for chapter in chapters} for scene in scenes)
    assert all(seg["scene_id"] in {scene["id"] for scene in scenes} for seg in segments)

    _assert_spans_sequential(scenes)
    _assert_spans_sequential(segments)
    assert payload["metadata"]["segmentation_ok"] is True
    assert 0 < payload["metadata"]["coverage_ratio"] <= 1
