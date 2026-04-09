#!/usr/bin/env python3
import json
import time
from pathlib import Path

AUDIT_ROOT = Path("/Users/dylanyeh/plane_import/audit/v3")
OUT_JSON = AUDIT_ROOT / "cutover_hold_freshness_report_v1.json"
OUT_MD = AUDIT_ROOT / "cutover_hold_freshness_report_v1.md"


def utc_now() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def main() -> int:
    stability = load_json(AUDIT_ROOT / "stability_window_report_v1.json")
    hold_board = load_json(AUDIT_ROOT / "novel_system_release_hold_board_v2.json")
    checkpoint = load_json(AUDIT_ROOT / "novel_system_cutover_checkpoint_v2.json")
    truth = load_json(AUDIT_ROOT / "truth_seal_alignment_report_v1.json")

    evaluation = stability["evaluation"]
    stability_pass = evaluation["result"] == "PASS"
    hold_truth = hold_board["release_hold_truth"]
    blocking_condition = "RH-STAB-001" if not stability_pass else (hold_truth.get("reason_codes") or [None])[0]

    payload = {
        "schema": "cutover_hold_freshness_report_v1",
        "generated_at_utc": utc_now(),
        "target_task_id": "QA-NS-CUTOVER-HOLD-FRESHNESS-001-IMPL-v1",
        "precedence_order": [
            "cutover_checkpoint",
            "release_hold_board",
            "truth_seal_alignment",
            "stability_window_report",
        ],
        "stability": {
            "result": evaluation["result"],
            "reason": evaluation["reason"],
            "coverage_hours": evaluation["coverage_hours"],
            "cutover_gate": evaluation["cutover_gate"],
        },
        "release_hold_board": {
            "status": hold_truth.get("status"),
            "reason_codes": hold_truth.get("reason_codes", []),
            "release_readiness": hold_board.get("release_readiness"),
        },
        "cutover_checkpoint": {
            "result": checkpoint.get("result"),
            "release_readiness": checkpoint.get("release_readiness"),
        },
        "truth_seal_alignment": {
            "status": truth.get("status"),
            "release_guidance": truth.get("release_guidance"),
            "truth_sealed_count": truth.get("truth_sealed_count"),
        },
        "highest_precedence_current_release_truth": checkpoint.get("result"),
        "blocking_condition": blocking_condition,
        "release_status": "HOLD",
        "release_readiness": "NO_GO",
        "cutover_allowed": False,
        "eligible_for_future_cutover_recert": stability_pass,
    }
    OUT_JSON.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    lines = [
        "# Cutover Hold Freshness Report v1",
        "",
        f"- target_task_id: `{payload['target_task_id']}`",
        f"- highest_precedence_current_release_truth: `{payload['highest_precedence_current_release_truth']}`",
        f"- stability_result: `{payload['stability']['result']}`",
        f"- stability_coverage_hours: `{payload['stability']['coverage_hours']}`",
        f"- release_status: `{payload['release_status']}`",
        f"- release_readiness: `{payload['release_readiness']}`",
        f"- cutover_allowed: `{payload['cutover_allowed']}`",
        f"- eligible_for_future_cutover_recert: `{payload['eligible_for_future_cutover_recert']}`",
        f"- blocking_condition: `{payload['blocking_condition']}`",
    ]
    OUT_MD.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("RESULT=PASS report=cutover_hold_freshness_report_v1.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
