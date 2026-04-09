import json
from pathlib import Path

from scripts.tools.combined_corrective_story_v1_common import (
    BANNED_SUBSTRINGS,
    INPUT_PATHS,
    build_after_leak_report,
    build_leak_report,
    build_rewrite_bundle,
    load_voice_registry,
    parse_story_chapters,
)


def test_meta_leak_report_detects_known_source_phrases() -> None:
    chapters = parse_story_chapters(Path(INPUT_PATHS["story_md"]).read_text())
    report = build_leak_report(chapters)
    assert report["leak_count"] > 0
    assert report["counts_by_matched_phrase"]["章義務卡"] >= 15
    assert report["counts_by_matched_phrase"]["場景義務卡"] >= 15
    assert report["counts_by_matched_phrase"]["新增的是"] >= 15


def test_rewrite_bundle_produces_three_clean_scene_chapters() -> None:
    detail = json.loads(Path(INPUT_PATHS["detail_outline"]).read_text())
    route = json.loads(Path(INPUT_PATHS["selected_route"]).read_text())
    voice = load_voice_registry()
    strategy, rewrites = build_rewrite_bundle(detail, route, voice)

    assert [item["chapter_id"] for item in strategy["chapters"]] == ["ch-01", "ch-02", "ch-03"]
    assert build_after_leak_report(rewrites)["leak_count"] == 0
    for text in rewrites.values():
        assert text.startswith("# 第")
        parsed = parse_story_chapters(text)
        assert len(parsed) == 1
        metrics_source = parsed[0]["body"]
        assert "“" in metrics_source
        assert not any(token in metrics_source for token in BANNED_SUBSTRINGS)
