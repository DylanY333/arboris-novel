import json
from pathlib import Path

from scripts.tools.combined_corrective_story_v1_common import BOARD_JSON_PATH, QA_OUTPUTS


def test_corrective_pilot_review_and_board_contract() -> None:
    review = json.loads(Path(QA_OUTPUTS["json"]).read_text())
    board = json.loads(Path(BOARD_JSON_PATH).read_text())

    assert review["schema"] == "corrective_pilot_review_v1"
    assert board["schema"] == "fullchain_validation_board_corrective_pilot_v1"
    assert review["status"] == "PASS"
    assert review["reason_codes"] == []
    assert board["overall_status"] == "PASS"
    assert board["pilot_rollout_authorized"] is True
    assert board["reason_codes"] == []
    assert review["route_beat_realization"]["route_beat_realization_score"] == 1.0
    assert review["voice_metrics"]["voice_separation_score"] >= 0.70
    assert review["reader_metrics"]["reader_pull_score"] >= 0.70
