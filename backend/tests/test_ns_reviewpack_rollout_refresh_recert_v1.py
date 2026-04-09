import json
from pathlib import Path


def test_reviewpack_rollout_refresh_recert_outputs_and_contract() -> None:
    packet = json.loads(Path("/Users/dylanyeh/plane_import/audit/v3/chatgpt_review_packet_rollout_v2.json").read_text())

    assert packet["schema"] == "chatgpt_review_packet_rollout_v2"
    assert packet["governance_completeness"]["status"] == "PASS"
    assert packet["governance_completeness"]["checks"]["qa_status"] is True
    assert packet["narrative_completeness"]["status"] == "PROVEN"
