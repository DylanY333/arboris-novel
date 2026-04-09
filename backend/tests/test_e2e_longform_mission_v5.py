from __future__ import annotations

from scripts.tools.e2e_longform_mission_v5_common import (
    TARGET_WORD_COUNT_MAX,
    TARGET_WORD_COUNT_MIN,
    build_artifact_truth_report,
    build_engine_pack,
    build_obligations,
    build_prompt_manifest,
    build_review,
    build_route_bundle,
    build_selected_route,
    build_story_artifact,
    build_story_text,
    build_voice_registry,
)


def _build_story_bundle():
    engine = build_engine_pack()
    voices = build_voice_registry()
    route_bundle = build_route_bundle(engine)
    selected_route = build_selected_route(route_bundle)
    chapter_obligations, scene_obligations = build_obligations(engine, selected_route)
    story_text, chapter_ids, chapter_functions = build_story_text(engine, voices, selected_route)
    story_artifact = build_story_artifact(
        story_text,
        chapter_ids,
        chapter_functions,
        chapter_obligations,
        scene_obligations,
        selected_route,
        engine,
    )
    review = build_review(story_artifact, build_prompt_manifest(engine))
    truth = build_artifact_truth_report(story_artifact, review, selected_route, build_prompt_manifest(engine))
    return story_text, story_artifact, truth


def test_story_artifact_contains_v5_fields() -> None:
    _, story_artifact, truth = _build_story_bundle()
    assert story_artifact['schema'] == 'mission_story_artifact_v5'
    assert story_artifact['chapter_count'] == 15
    assert len(story_artifact['chapter_ids']) == 15
    assert len(story_artifact['chapter_functions']) == 15
    assert len(set(story_artifact['chapter_functions'])) == 15
    assert len(story_artifact['scene_obligation_refs']) == 15
    assert truth['artifact_self_consistency_status'] == 'PASS'
    assert truth['summary_vs_artifact_consistency_status'] == 'PASS'


def test_story_text_obeys_red_line_bans() -> None:
    story_text, story_artifact, truth = _build_story_bundle()
    assert '【' not in story_text
    assert 'internal_signal' not in story_text
    assert 'engine_id' not in story_text
    assert truth['language_purity_status'] == 'PASS'
    assert truth['chapter_uniqueness_status'] == 'PASS'
    assert truth['story_structure_truth_status'] == 'PASS'
    assert TARGET_WORD_COUNT_MIN <= story_artifact['word_count'] <= TARGET_WORD_COUNT_MAX
