import json
from pathlib import Path

from scripts.tools.dual_track_followup_v1_common import TRACK_B_FAMILY_ID


def test_reviewpack_rollout_outputs_and_contract() -> None:
    packet = json.loads(Path("/Users/dylanyeh/plane_import/audit/v3/chatgpt_review_packet_rollout_v1.json").read_text())
    validation = json.loads(Path("/Users/dylanyeh/plane_import/audit/v3/chatgpt_review_packet_rollout_v1_validation.json").read_text())
    hashes = json.loads(Path("/Users/dylanyeh/plane_import/audit/v3/chatgpt_review_packet_rollout_v1_hashes.json").read_text())

    assert packet["schema"] == "chatgpt_review_packet_rollout_v1"
    assert packet["artifact_family_id"] == TRACK_B_FAMILY_ID
    assert packet["track_b_verdict"] == "HOLD"
    assert packet["governance_completeness"]["status"] == "PASS"
    assert packet["narrative_completeness"]["status"] == "UNPROVEN"
    assert validation["status"] == "PASS"
    assert any(row["label"] == "rollout_story_artifact" for row in packet["artifact_index"])
    assert any(row["label"] == "packet_json" for row in hashes["hashes"])

