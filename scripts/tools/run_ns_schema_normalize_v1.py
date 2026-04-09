#!/usr/bin/env python3
from __future__ import annotations

from combined_corrective_contracts_v1_common import (
    AUTHORITY_RECEIPT_PATH,
    BOARD_PATH,
    COMPAT_OUTPUTS,
    ENGINE_REGISTRY_PATH,
    ENGINE_SENTINEL_PATH,
    LOCK_RECERT_PATH,
    NARRATIVE_SENTINEL_PATH,
    NORMALIZED_PATHS,
    PROMPT_GOV_PATH,
    PROMPTS_MANIFEST_PATH,
    STORY_ARTIFACT_PATH,
    TRUTH_REPORT_PATH,
    UI_PACKET_PATH,
    VOICE_REGISTRY_PATH,
    build_authority_status,
    build_machine_migration_matrix,
    build_normalization_report,
    build_retention_receipt,
    durable_roots_from_sentinel,
    load_json,
    normalize_board,
    normalize_prompt_governance,
    normalize_story_artifact,
    normalize_truth_report,
    normalize_ui_packet,
    normalize_voice_registry,
    render_normalization_report,
    sha256_file,
    collect_input_hashes,
    write_json,
    write_markdown,
)


def _build_compat_receipt(report: dict, retention_receipt: dict) -> dict:
    return {
        "schema": "contract_normalization_receipt_v1",
        "generated_at_utc": report["generated_at_utc"],
        "status": report["status"],
        "normalized_contract_dir": str(NORMALIZED_PATHS["voice"].parent),
        "migration_matrix_json": str(COMPAT_OUTPUTS["migration_matrix_json"]),
        "normalized_artifacts": report["normalized_artifacts"],
        "retention_receipt_ref": str(NORMALIZED_PATHS["retention"]),
        "durable_output_status": retention_receipt["durable_output_status"],
        "no_overwrite_check": retention_receipt["no_overwrite_check"],
    }


def _render_compat_receipt(receipt: dict) -> str:
    return "\n".join(
        [
            "# Contract Normalization Receipt v1",
            "",
            f"- status: `{receipt['status']}`",
            f"- normalized_contract_dir: `{receipt['normalized_contract_dir']}`",
            f"- migration_matrix_json: `{receipt['migration_matrix_json']}`",
            f"- retention_receipt_ref: `{receipt['retention_receipt_ref']}`",
            f"- durable_output_status: `{receipt['durable_output_status']}`",
            f"- no_overwrite_check: `{receipt['no_overwrite_check']['passed']}`",
        ]
    )


def main() -> int:
    input_hashes_before = collect_input_hashes()

    engine_registry = load_json(ENGINE_REGISTRY_PATH)
    voice_source = load_json(VOICE_REGISTRY_PATH)
    story_source = load_json(STORY_ARTIFACT_PATH)
    truth_source = load_json(TRUTH_REPORT_PATH)
    ui_source = load_json(UI_PACKET_PATH)
    prompt_manifest = load_json(PROMPTS_MANIFEST_PATH)
    prompt_review = load_json(PROMPT_GOV_PATH)
    board_source = load_json(BOARD_PATH)
    engine_sentinel = load_json(ENGINE_SENTINEL_PATH)
    narrative_sentinel = load_json(NARRATIVE_SENTINEL_PATH)
    authority_receipt = load_json(AUTHORITY_RECEIPT_PATH)
    lock_recert = load_json(LOCK_RECERT_PATH)

    durable_roots = durable_roots_from_sentinel(engine_sentinel)
    authority_status = build_authority_status(
        engine_sentinel,
        narrative_sentinel,
        authority_receipt,
        lock_recert,
    )

    voice_normalized = normalize_voice_registry(voice_source)
    prompt_normalized = normalize_prompt_governance(prompt_review, prompt_manifest, story_source)
    story_normalized = normalize_story_artifact(
        story_source,
        engine_registry,
        voice_normalized,
        authority_status,
        durable_roots,
    )
    ui_normalized = normalize_ui_packet(
        ui_source,
        story_normalized,
        prompt_normalized,
        voice_normalized,
    )
    truth_normalized = normalize_truth_report(
        truth_source,
        story_normalized,
        ui_normalized,
        prompt_normalized,
        voice_normalized,
    )
    board_normalized = normalize_board(
        board_source,
        story_normalized,
        ui_normalized,
        prompt_normalized,
        voice_normalized,
    )

    write_json(NORMALIZED_PATHS["voice"], voice_normalized)
    write_json(NORMALIZED_PATHS["prompt"], prompt_normalized)
    write_json(NORMALIZED_PATHS["story"], story_normalized)
    write_json(NORMALIZED_PATHS["ui"], ui_normalized)
    write_json(NORMALIZED_PATHS["truth"], truth_normalized)
    write_json(NORMALIZED_PATHS["board"], board_normalized)

    input_hashes_after = collect_input_hashes()
    output_hashes = {
        str(path): sha256_file(path)
        for key, path in NORMALIZED_PATHS.items()
        if key not in {"report_json", "report_md", "retention"}
    }
    retention_receipt = build_retention_receipt(
        input_hashes_before,
        output_hashes,
        input_hashes_after,
        durable_roots,
    )
    write_json(NORMALIZED_PATHS["retention"], retention_receipt)

    report = build_normalization_report(
        story_normalized,
        truth_normalized,
        ui_normalized,
        prompt_normalized,
        board_normalized,
        voice_normalized,
        NORMALIZED_PATHS["retention"],
    )
    write_json(NORMALIZED_PATHS["report_json"], report)
    write_markdown(NORMALIZED_PATHS["report_md"], render_normalization_report(report))

    migration_matrix = build_machine_migration_matrix()
    compat_receipt = _build_compat_receipt(report, retention_receipt)
    write_json(COMPAT_OUTPUTS["migration_matrix_json"], migration_matrix)
    write_json(COMPAT_OUTPUTS["normalization_receipt_json"], compat_receipt)
    write_markdown(COMPAT_OUTPUTS["normalization_receipt_md"], _render_compat_receipt(compat_receipt))

    if report["status"] != "PASS":
        print("RESULT=FAIL ns_schema_normalize_v1")
        return 1
    if retention_receipt["durable_output_status"] != "PASS":
        print("RESULT=FAIL ns_schema_normalize_v1 durable_retention")
        return 1
    if not retention_receipt["no_overwrite_check"]["passed"]:
        print("RESULT=FAIL ns_schema_normalize_v1 overwrite_detected")
        return 1

    print(
        "RESULT=PASS ns_schema_normalize_v1 "
        f"report_json={NORMALIZED_PATHS['report_json']} "
        f"retention_json={NORMALIZED_PATHS['retention']}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
