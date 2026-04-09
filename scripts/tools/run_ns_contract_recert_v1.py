#!/usr/bin/env python3
from __future__ import annotations

from typing import Any

from combined_corrective_contracts_v1_common import (
    COMPAT_OUTPUTS,
    NORMALIZED_PATHS,
    RECERT_PATHS,
    load_json,
    render_recert_report,
    write_json,
    write_markdown,
)


def _check(check_id: str, passed: bool, detail: str, reason_code: str | None = None) -> dict[str, Any]:
    payload: dict[str, Any] = {
        "check_id": check_id,
        "status": "PASS" if passed else "FAIL",
        "detail": detail,
    }
    if reason_code and not passed:
        payload["reason_code"] = reason_code
    return payload


def build_recert_report(
    voice_registry: dict[str, Any],
    story_artifact: dict[str, Any],
    truth_report: dict[str, Any],
    ui_packet: dict[str, Any],
    prompt_packet: dict[str, Any],
    board_packet: dict[str, Any],
    retention_receipt: dict[str, Any],
) -> dict[str, Any]:
    checks = [
        _check(
            "voice_registry_schema_normalized",
            "voice_registry_version" in voice_registry and isinstance(voice_registry.get("characters"), list),
            "voice registry exposes canonical `voice_registry_version + characters` contract",
            "NG-CORR-004",
        ),
        _check(
            "story_artifact_backfills_present",
            all(
                key in story_artifact
                for key in [
                    "engine_version",
                    "voice_registry_version",
                    "host_lock_status",
                    "engine_authority_sentinel_status",
                    "narrative_authority_sentinel_status",
                    "durable_retention_status",
                ]
            ),
            "story artifact exposes engine/voice/authority/durable contract fields",
            "NG-CORR-004",
        ),
        _check(
            "truth_report_final_verdict_present",
            "final_verdict" in truth_report and "cross_surface_id_status" in truth_report,
            "truth report exposes `final_verdict` and `cross_surface_id_status`",
            "NG-CORR-004",
        ),
        _check(
            "ui_packet_top_level_ids_present",
            all(
                key in ui_packet
                for key in [
                    "engine_id",
                    "engine_version",
                    "selected_branch_id",
                    "chapter_obligation_ids",
                    "scene_obligation_ids",
                    "prompt_verdict_ids",
                    "voice_registry_version",
                ]
            ),
            "ui packet exposes cross-surface IDs at top level",
            "NG-CORR-005",
        ),
        _check(
            "cross_surface_ids_consistent",
            ui_packet.get("engine_id") == story_artifact.get("engine_id")
            and ui_packet.get("engine_version") == story_artifact.get("engine_version")
            and ui_packet.get("selected_branch_id") == story_artifact.get("selected_branch_id")
            and list(ui_packet.get("chapter_obligation_ids", []))
            == list(story_artifact.get("chapter_obligation_refs", []))
            and list(ui_packet.get("scene_obligation_ids", []))
            == list(story_artifact.get("scene_obligation_refs", []))
            and list(ui_packet.get("prompt_verdict_ids", []))
            == list(prompt_packet.get("prompt_verdict_ids", []))
            and ui_packet.get("voice_registry_version") == voice_registry.get("voice_registry_version")
            and truth_report.get("cross_surface_id_status") == "PASS"
            and board_packet.get("cross_surface_id_status") == "PASS",
            "story/ui/prompt/voice/board cross-surface IDs align",
            "NG-CORR-005",
        ),
        _check(
            "prompt_governance_normalized",
            isinstance(prompt_packet.get("prompts_used"), list)
            and isinstance(prompt_packet.get("family_reviews"), list)
            and isinstance(prompt_packet.get("rollback_snapshot_ids"), list)
            and prompt_packet.get("final_verdict") == "PASS",
            "prompt governance exposes normalized prompt/review/rollback contract",
            "NG-CORR-004",
        ),
        _check(
            "authority_wiring_pass",
            all(
                story_artifact.get(key) == "PASS"
                for key in [
                    "host_lock_status",
                    "engine_authority_sentinel_status",
                    "narrative_authority_sentinel_status",
                ]
            ),
            "authority and host lock statuses are machine-visible and passing",
            "NG-HOSTLOCK-001",
        ),
        _check(
            "durable_retention_pass",
            story_artifact.get("durable_retention_status") == "PASS"
            and retention_receipt.get("durable_output_status") == "PASS"
            and retention_receipt.get("no_overwrite_check", {}).get("passed") is True,
            "normalized outputs are durable and v5 canonical inputs were not overwritten",
            "NG-DURABLE-001",
        ),
        _check(
            "board_reason_code_ready",
            isinstance(board_packet.get("reason_codes"), list)
            and board_packet.get("reason_code_contract_status") == "PASS",
            "board packet is reason-code ready",
            "NG-CORR-004",
        ),
    ]
    reason_codes = sorted(
        {
            check["reason_code"]
            for check in checks
            if check["status"] == "FAIL" and check.get("reason_code")
        }
    )
    all_pass = all(check["status"] == "PASS" for check in checks)
    return {
        "schema": "contract_recert_report_v1",
        "status": "PASS" if all_pass else "FAIL",
        "all_pass": all_pass,
        "checks": checks,
        "reason_codes": reason_codes,
        "board_consumer_ready_status": "PASS" if all_pass else "FAIL",
        "seal_consumer_ready_status": "PASS" if all_pass else "FAIL",
        "normalized_inputs": {
            "voice_registry": str(NORMALIZED_PATHS["voice"]),
            "story_artifact": str(NORMALIZED_PATHS["story"]),
            "truth_report": str(NORMALIZED_PATHS["truth"]),
            "ui_human_packet": str(NORMALIZED_PATHS["ui"]),
            "prompt_governance": str(NORMALIZED_PATHS["prompt"]),
            "board": str(NORMALIZED_PATHS["board"]),
            "retention_receipt": str(NORMALIZED_PATHS["retention"]),
        },
    }


def main() -> int:
    voice_registry = load_json(NORMALIZED_PATHS["voice"])
    story_artifact = load_json(NORMALIZED_PATHS["story"])
    truth_report = load_json(NORMALIZED_PATHS["truth"])
    ui_packet = load_json(NORMALIZED_PATHS["ui"])
    prompt_packet = load_json(NORMALIZED_PATHS["prompt"])
    board_packet = load_json(NORMALIZED_PATHS["board"])
    retention_receipt = load_json(NORMALIZED_PATHS["retention"])

    report = build_recert_report(
        voice_registry,
        story_artifact,
        truth_report,
        ui_packet,
        prompt_packet,
        board_packet,
        retention_receipt,
    )
    write_json(RECERT_PATHS["json"], report)
    write_markdown(RECERT_PATHS["md"], render_recert_report(report))
    write_json(COMPAT_OUTPUTS["contract_recert_json"], report)
    write_markdown(COMPAT_OUTPUTS["contract_recert_md"], render_recert_report(report))

    if report["status"] != "PASS":
        print(
            "RESULT=FAIL ns_contract_recert_v1 "
            f"reason_codes={','.join(report['reason_codes']) or 'none'}"
        )
        return 1

    print(
        "RESULT=PASS ns_contract_recert_v1 "
        f"report_json={RECERT_PATHS['json']} report_md={RECERT_PATHS['md']}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
