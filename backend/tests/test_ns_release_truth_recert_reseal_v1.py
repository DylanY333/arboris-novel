import json
from pathlib import Path


def test_release_truth_recert_reseal_contract() -> None:
    review = json.loads(Path("/Users/dylanyeh/plane_import/audit/v3/release_truth_recert_v1.json").read_text())

    assert review["schema"] == "release_truth_recert_v1"
    assert review["status"] == "PASS"
    assert review["release_status"] == "HOLD"
    assert review["release_readiness"] == "NO_GO"
    assert review["release_reason_codes"] == ["RH-STAB-001"]
