import json
from pathlib import Path

from scripts.tools.combined_corrective_rollout_v1_common import BOARD_JSON_PATH, ROLLOUT_QA_OUTPUTS


def test_corrective_rollout_review_and_board_contract() -> None:
    review = json.loads(Path(ROLLOUT_QA_OUTPUTS["json"]).read_text())
    board = json.loads(Path(BOARD_JSON_PATH).read_text())

    assert review["schema"] == "corrective_rollout_review_v1"
    assert board["schema"] == "fullchain_validation_board_corrective_rollout_v1"
    assert review["status"] == "PASS"
    assert review["rollout_reason_codes"] == []
    assert review["release_reason_codes"] == ["RH-STAB-001"]
    assert board["rollout_status"] == "PASS"
    assert board["cutover_status"] == "HOLD"
    assert board["rollout_reason_codes"] == []
    assert board["cutover_reason_codes"] == ["RH-STAB-001"]
    assert review["route_beat_realization"]["route_beat_realization_score"] == 1.0
    assert review["voice_metrics"]["voice_separation_score"] >= 0.70
    assert review["reader_metrics"]["reader_pull_score"] >= 0.70
