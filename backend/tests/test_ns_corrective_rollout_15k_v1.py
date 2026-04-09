import json
from pathlib import Path

from scripts.tools.rollout_truth_hardening_v1_common import (
    ROLLOUT_15K_METRIC_JSON,
    ROLLOUT_PACKET_V2_JSON,
    ROLLOUT_V2_OUTPUTS,
    TARGET_CHARACTER_COUNT_MIN,
)


def test_rollout_15k_outputs_and_packet_contract() -> None:
    story = json.loads(Path(ROLLOUT_V2_OUTPUTS["story_artifact"]).read_text())
    metric = json.loads(Path(ROLLOUT_15K_METRIC_JSON).read_text())
    packet = json.loads(Path(ROLLOUT_PACKET_V2_JSON).read_text())
    story_text = Path(ROLLOUT_V2_OUTPUTS["story_md"]).read_text()

    assert story["schema"] == "mission_story_artifact_v5_corrective_rollout_v2"
    assert story["chapter_count"] == 15
    assert story["word_count"] >= TARGET_CHARACTER_COUNT_MIN
    assert metric["status"] == "PASS"
    assert metric["declared_word_count"] == metric["actual_character_count"]
    assert metric["chapter_heading_count"] == 15
    assert packet["schema"] == "chatgpt_review_packet_rollout_v2"
    assert packet["track_b_verdict"] == "HOLD"
    assert packet["governance_completeness"]["status"] == "PASS"
    assert packet["governance_completeness"]["checks"]["qa_status"] is True
    assert packet["narrative_completeness"]["status"] == "PROVEN"
    assert packet["release_readiness"] == "NO_GO"
    assert "# 第15章" in story_text
