import json
from pathlib import Path


REPORT_JSON = Path("/Users/dylanyeh/plane_import/audit/v3/stability_gap_diagnostic_report_v1.json")
FIX_PLAN_MD = Path("/Users/dylanyeh/plane_import/audit/v3/stability_gap_fix_plan_v1.md")


def test_stability_gap_diag_outputs_and_contract() -> None:
    report = json.loads(REPORT_JSON.read_text())
    fix_plan = FIX_PLAN_MD.read_text()

    assert report["schema"] == "stability_gap_diagnostic_report_v1"
    assert report["status"] == "PASS"
    assert report["release_guidance"] == "HOLD"
    assert report["release_or_cutover_override"] is False
    assert report["root_cause"]["category"] == "launchd_runtime_gap"
    assert len(report["active_window_gaps"]) > 0
    assert report["largest_relevant_gap"]["gap_minutes"] == max(
        gap["gap_minutes"] for gap in report["active_window_gaps"]
    )
    assert report["runtime_snapshot"]["launchagent_plist_present"] is True
    assert report["runtime_snapshot"]["launchctl_list_contains_label"] is False
    assert "launchctl bootstrap" in fix_plan
    assert "launchctl print gui/$UID/ai.codex.auto_exec_entrypoint_v1" in fix_plan
