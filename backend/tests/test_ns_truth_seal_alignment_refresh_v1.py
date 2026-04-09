import json
from pathlib import Path


def test_truth_seal_alignment_refresh_report_contract() -> None:
    report = json.loads(Path("/Users/dylanyeh/plane_import/audit/v3/truth_seal_alignment_report_v1.json").read_text())

    assert report["schema"] == "truth_seal_alignment_report_v1"
    assert report["status"] == "PASS"
    assert report["mechanical_sealed_count"] == 4
    assert report["truth_sealed_count"] == 4
    assert report["historical_truth_sealed_count"] == 0
    assert report["release_guidance"] == "HOLD"
    assert report["release_truth"]["release_hold_status"] == "HOLD"
    assert report["release_truth"]["release_readiness"] == "NO_GO"
