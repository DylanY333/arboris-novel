import json
from pathlib import Path

from scripts.tools.rollout_truth_hardening_v1_common import ROLLOUT_15K_QA_JSON


def test_rollout_15k_qa_recert_review_contract() -> None:
    review = json.loads(Path(ROLLOUT_15K_QA_JSON).read_text())

    assert review["schema"] == "rollout_15k_qa_review_v1"
    assert review["status"] == "PASS"
    assert review["governance_completeness"]["status"] == "PASS"
    assert review["narrative_completeness"]["status"] == "PASS"
    assert review["release_status"] == "HOLD"
