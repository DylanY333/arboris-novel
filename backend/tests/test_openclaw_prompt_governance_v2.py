from __future__ import annotations

from scripts.tools.validate_openclaw_prompt_governance_v2 import build_packet


def test_prompt_governance_review_packet_v2_has_required_shape() -> None:
    packet = build_packet()
    assert packet['schema'] == 'openclaw_prompt_governance_review_packet_v2'
    assert packet['final_verdict'] == 'PASS'
    assert packet['reviewed_prompt_family_count'] == 8
    assert packet['node_coverage_status'] == 'PASS'
    assert packet['rollback_ready'] is True
    assert len(packet['family_reviews']) == 8
    assert any(item['family_key'] == 'prompt_review' for item in packet['family_reviews'])
    for item in packet['family_reviews']:
        assert item['proposal']
        assert item['diff']['before']
        assert item['diff']['after']
        assert item['expected_delta']
        assert item['rollback_snapshot']
