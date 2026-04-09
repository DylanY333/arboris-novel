import json
from pathlib import Path


def test_historical_evidence_supersede_report_contract() -> None:
    report = json.loads(
        Path("/Users/dylanyeh/plane_import/audit/v3/historical_evidence_supersede_report_v1.json").read_text()
    )

    assert report["schema"] == "historical_evidence_supersede_report_v1"
    assert report["status"] == "PASS"
    assert report["historical_guard_only_count"] == 4
    assert report["recert_truth_sealed_count"] == 4
    assert report["historical_truth_sealed_count"] == 0
    assert report["release_guidance"] == "HOLD"
    assert len(report["mappings"]) == 4

    for row in report["mappings"]:
        assert row["supersede_status"] == "PASS"
        assert row["archival_only"] is True
        assert row["release_primary"] is True
        assert row["historical_guard_only"] is True
        assert row["historical_command_count"] <= 1
        assert row["recert_command_count"] >= 3
        assert row["historical_landing_level"] != "Implemented"
        assert row["historical_truth_level"] != "Implemented"
        assert row["recert_landing_level"] == "Implemented"
        assert row["recert_truth_level"] == "Implemented"
