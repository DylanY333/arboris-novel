#!/usr/bin/env python3
from __future__ import annotations

import json
from pathlib import Path

from scripts.tools.e2e_longform_mission_v5_common import (
    MISSION_ID,
    build_artifact_truth_report,
    build_character_cards,
    build_detail_outline,
    build_engine_pack,
    build_markdown_review,
    build_markdown_story,
    build_mission_board,
    build_obligations,
    build_outline,
    build_paths,
    build_prompt_manifest,
    build_review,
    build_route_bundle,
    build_selected_route,
    build_story_artifact,
    build_story_text,
    build_voice_registry,
    build_worldbook,
    write_json,
    write_markdown,
)


def main() -> int:
    engine = build_engine_pack()
    voices = build_voice_registry()
    worldbook = build_worldbook()
    route_bundle = build_route_bundle(engine)
    selected_route = build_selected_route(route_bundle)
    outline = build_outline(engine, selected_route)
    chapter_obligations, scene_obligations = build_obligations(engine, selected_route)
    detail_outline = build_detail_outline(chapter_obligations, scene_obligations)
    prompt_manifest = build_prompt_manifest(engine)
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
    characters = build_character_cards(voices)
    review = build_review(story_artifact, prompt_manifest)
    truth_report = build_artifact_truth_report(story_artifact, review, selected_route, prompt_manifest)
    board = build_mission_board(story_artifact, review, truth_report)
    paths = build_paths()

    write_json(paths['worldbook_json'], worldbook)
    write_json(paths['characters_json'], characters)
    write_json(paths['outline_json'], outline)
    write_json(paths['detail_outline_json'], detail_outline)
    write_json(paths['route_json'], route_bundle)
    write_json(paths['selected_route_json'], selected_route)
    write_json(paths['story_json'], story_artifact)
    write_markdown(paths['story_md'], build_markdown_story(story_text))
    write_json(paths['review_json'], review)
    write_markdown(paths['review_md'], build_markdown_review(review, truth_report))
    write_json(paths['truth_json'], truth_report)
    write_markdown(paths['truth_md'], build_markdown_review(review, truth_report))
    write_json(paths['prompts_json'], prompt_manifest)
    write_json(paths['board_json'], board)
    write_markdown(paths['board_md'], json.dumps(board, ensure_ascii=False, indent=2))

    summary = {
        'schema': 'run_e2e_longform_mission_v5_summary',
        'mission_id': MISSION_ID,
        'engine_id': engine['engine_id'],
        'selected_branch_id': selected_route['selected_branch_id'],
        'word_count': story_artifact['word_count'],
        'chapter_count': story_artifact['chapter_count'],
        'final_verdict': review['final_verdict'],
        'story_artifact_path': str(paths['story_json']),
        'story_markdown_path': str(paths['story_md']),
        'review_path': str(paths['review_json']),
        'truth_report_path': str(paths['truth_json']),
        'board_path': str(paths['board_json']),
    }
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
