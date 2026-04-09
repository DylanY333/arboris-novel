import json
from pathlib import Path


def test_runjson_evidence_hardening_report_contract() -> None:
    report = json.loads(Path("/Users/dylanyeh/plane_import/audit/v3/executable_evidence_capture_report_v1.json").read_text())

    assert report["schema"] == "executable_evidence_capture_report_v1"
    assert report["status"] == "PASS"
    assert report["minimum_target_command_count"] == 3
    assert report["audited_task_count"] == 4
    assert any(row["task_id"] == "NS-REVIEWPACK-ROLLOUT-REFRESH-001-IMPL-v1" for row in report["tasks"])
    assert any(row["guard_only"] is True for row in report["tasks"])
