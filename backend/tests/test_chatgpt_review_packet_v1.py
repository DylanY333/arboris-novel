from __future__ import annotations

from scripts.tools.build_chatgpt_review_packet_v1 import build_board, build_packet


def test_build_board_sets_release_hold_when_only_stability_fails() -> None:
    data = {
        'story': {'title': '赤潮航港失图录'},
        'review': {'final_verdict': 'PASS'},
        'truth': {'artifact_self_consistency_status': 'PASS', 'story_structure_truth_status': 'PASS'},
        'full_ui': {'status': 'PASS'},
        'lisa_ui': {'status': 'PASS'},
        'prompt': {'final_verdict': 'PASS', 'node_coverage_status': 'PASS'},
        'zero': {'status': 'PASS'},
        'stability': {'result': 'FAIL', 'reason': 'insufficient_window'},
    }
    board = build_board(data)
    assert board['product_flow_truth']['status'] == 'PASS'
    assert board['content_truth']['status'] == 'PASS'
    assert board['openclaw_truth']['status'] == 'PASS'
    assert board['prompt_governance_truth']['status'] == 'PASS'
    assert board['release_cutover_truth']['status'] == 'FAIL'
    assert board['release_readiness'] == 'NO_GO'
    assert board['overall_status'] == 'PASS_WITH_RELEASE_HOLD'


def test_build_packet_contains_review_questions_and_index() -> None:
    board = {
        'product_flow_truth': {'status': 'PASS', 'detail': 'ok'},
        'content_truth': {'status': 'PASS', 'detail': 'ok'},
        'openclaw_truth': {'status': 'PASS', 'detail': 'ok'},
        'prompt_governance_truth': {'status': 'PASS', 'detail': 'ok'},
        'release_cutover_truth': {'status': 'FAIL', 'detail': 'insufficient_window'},
        'release_readiness': 'NO_GO',
        'overall_status': 'PASS_WITH_RELEASE_HOLD',
    }
    packet = build_packet(board, [{'label': 'story', 'path': '/tmp/story.md', 'sha256': 'abc'}], {'story': {'title': '赤潮航港失图录'}})
    assert packet['schema'] == 'chatgpt_review_packet_v1'
    assert packet['artifact_index'][0]['label'] == 'story'
    assert len(packet['review_questions']) >= 6
    assert '內容真相' in packet['review_checklist']
