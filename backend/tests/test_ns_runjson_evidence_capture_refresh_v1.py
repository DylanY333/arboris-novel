import json
from pathlib import Path


def test_runjson_evidence_capture_refresh_report_contract() -> None:
    report = json.loads(Path("/Users/dylanyeh/plane_import/audit/v3/executable_evidence_capture_report_v1.json").read_text())

    assert report["schema"] == "executable_evidence_capture_report_v1"
    assert report["status"] == "PASS"
    assert report["minimum_target_command_count"] == 3
    assert report["audited_task_count"] == 4
    assert len(report["historical_tasks"]) == 4
    assert len(report["tasks"]) == 4
    assert report["historical_guard_only_count"] >= 1
    assert report["recert_implemented_count"] == 4
