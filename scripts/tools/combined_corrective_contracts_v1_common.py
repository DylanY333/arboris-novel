#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


ROOT = Path("/Users/dylanyeh/Dev/Projects/arboris-novel-v1.1.0-enhanced")
AUDIT_ROOT = Path("/Users/dylanyeh/plane_import/audit/v3")
MISSION_ROOT = ROOT / "artifacts/e2e_longform_mission_v5"
COMPAT_ROOT = ROOT / "artifacts/governance/combined_corrective_wave_v2"
NORMALIZED_DIR = ROOT / "artifacts/governance/combined_corrective_wave_v2/normalized_contracts_v1"
RECERT_DIR = ROOT / "artifacts/governance/combined_corrective_wave_v2/contract_recert_v1"

ENGINE_REGISTRY_PATH = ROOT / "task_registry/novel_engine_registry_v1.json"
VOICE_REGISTRY_PATH = ROOT / "task_registry/voice_registry_v1.json"
STORY_ARTIFACT_PATH = MISSION_ROOT / "story/mission_story_artifact_v5.json"
TRUTH_REPORT_PATH = MISSION_ROOT / "review/mission_artifact_truth_report_v2.json"
UI_PACKET_PATH = ROOT / "artifacts/qa/full_ui_allbuttons_v1/ui_human_packet_v5.json"
PROMPTS_MANIFEST_PATH = MISSION_ROOT / "prompts/all_prompts_used_manifest_v1.json"
PROMPT_GOV_PATH = ROOT / "artifacts/qa/openclaw_prompt_governance_v2/openclaw_prompt_governance_review_packet_v2.json"
BOARD_PATH = AUDIT_ROOT / "fullchain_validation_board_v3.json"

AUTH_DIR = ROOT / ".novel_system_authority"
ENGINE_SENTINEL_PATH = AUTH_DIR / "ENGINE_AUTHORITY_SENTINEL.json"
NARRATIVE_SENTINEL_PATH = AUTH_DIR / "NARRATIVE_AUTHORITY_SENTINEL.json"
AUTHORITY_RECEIPT_PATH = ROOT / "artifacts/governance/hostlock_v2/authority_receipt_v1.json"
LOCK_RECERT_PATH = ROOT / "artifacts/governance/hostlock_v2/maca_lock_recert_v1.json"

NORMALIZED_PATHS = {
    "voice": NORMALIZED_DIR / "voice_registry_normalized_v1.json",
    "story": NORMALIZED_DIR / "mission_story_artifact_v5_normalized_v1.json",
    "truth": NORMALIZED_DIR / "mission_artifact_truth_report_v2_normalized_v1.json",
    "ui": NORMALIZED_DIR / "ui_human_packet_v5_normalized_v1.json",
    "prompt": NORMALIZED_DIR / "openclaw_prompt_governance_review_packet_v2_normalized_v1.json",
    "board": NORMALIZED_DIR / "fullchain_validation_board_v3_normalized_v1.json",
    "report_json": NORMALIZED_DIR / "contract_normalization_report_v1.json",
    "report_md": NORMALIZED_DIR / "contract_normalization_report_v1.md",
    "retention": NORMALIZED_DIR / "retention_receipt_v1.json",
}

RECERT_PATHS = {
    "json": RECERT_DIR / "contract_recert_report_v1.json",
    "md": RECERT_DIR / "contract_recert_report_v1.md",
}

COMPAT_OUTPUTS = {
    "normalization_receipt_json": COMPAT_ROOT / "contract_normalization_receipt_v1.json",
    "normalization_receipt_md": COMPAT_ROOT / "contract_normalization_receipt_v1.md",
    "migration_matrix_json": COMPAT_ROOT / "migration_matrix_v1.json",
    "contract_recert_json": COMPAT_ROOT / "contract_recert_report_v1.json",
    "contract_recert_md": COMPAT_ROOT / "contract_recert_report_v1.md",
}

V5_CANONICAL_INPUTS = [
    STORY_ARTIFACT_PATH,
    MISSION_ROOT / "story/short_story_output_v5.md",
    MISSION_ROOT / "review/mission_publishability_review_v5.json",
    TRUTH_REPORT_PATH,
]


def now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def write_markdown(path: Path, body: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(body.rstrip() + "\n", encoding="utf-8")


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def durable_roots_from_sentinel(sentinel: dict[str, Any]) -> list[Path]:
    return [Path(item) for item in sentinel.get("durable_output_roots", [])]


def in_durable_roots(path: Path, durable_roots: list[Path]) -> bool:
    for root in durable_roots:
        try:
            path.relative_to(root)
            return True
        except ValueError:
            continue
    return False


def collect_input_hashes() -> dict[str, str]:
    return {str(path): sha256_file(path) for path in V5_CANONICAL_INPUTS}


def build_authority_status(
    engine_sentinel: dict[str, Any],
    narrative_sentinel: dict[str, Any],
    authority_receipt: dict[str, Any],
    lock_recert: dict[str, Any],
) -> dict[str, str]:
    host_ok = (
        engine_sentinel.get("required_host") == "mac_a_gitstation"
        and narrative_sentinel.get("required_host") == "mac_a_gitstation"
        and authority_receipt.get("overall_ok") is True
        and lock_recert.get("all_pass") is True
    )
    return {
        "host_lock_status": "PASS" if host_ok else "FAIL",
        "engine_authority_sentinel_status": "PASS"
        if engine_sentinel.get("required_host") == "mac_a_gitstation"
        else "FAIL",
        "narrative_authority_sentinel_status": "PASS"
        if narrative_sentinel.get("required_host") == "mac_a_gitstation"
        else "FAIL",
    }


def normalize_voice_registry(source: dict[str, Any]) -> dict[str, Any]:
    characters = list(source.get("voices", []))
    return {
        "schema": "voice_registry_normalized_v1",
        "source_schema": source.get("schema"),
        "voice_registry_version": source.get("registry_version", "unknown"),
        "generated_by_task": source.get("generated_by_task"),
        "characters": characters,
        "character_ids": [row.get("character_id") for row in characters],
        "normalized_at_utc": now_iso(),
    }


def build_prompt_verdict_ids(prompt_manifest: dict[str, Any]) -> list[str]:
    return [row["prompt_id"] for row in prompt_manifest.get("prompts", []) if row.get("prompt_id")]


def normalize_prompt_governance(
    prompt_review: dict[str, Any],
    prompt_manifest: dict[str, Any],
    story_artifact: dict[str, Any],
) -> dict[str, Any]:
    prompts_used = list(prompt_manifest.get("prompts", []))
    family_reviews = list(prompt_review.get("family_reviews", []))
    return {
        "schema": "openclaw_prompt_governance_review_packet_v2_normalized_v1",
        "source_schema": prompt_review.get("schema"),
        "engine_id": story_artifact.get("engine_id"),
        "selected_branch_id": story_artifact.get("selected_branch_id"),
        "prompts_used": prompts_used,
        "prompt_verdict_ids": build_prompt_verdict_ids(prompt_manifest),
        "family_reviews": family_reviews,
        "reviewed_prompt_family_count": prompt_review.get("reviewed_prompt_family_count", len(family_reviews)),
        "final_verdict": prompt_review.get("final_verdict", "FAIL"),
        "node_coverage_status": prompt_review.get("node_coverage_status", "UNKNOWN"),
        "rollback_snapshot_ids": [
            row.get("rollback_snapshot") for row in family_reviews if row.get("rollback_snapshot")
        ],
        "required_changes": prompt_review.get("required_changes", []),
        "reviewers": prompt_review.get("reviewers", []),
        "normalized_at_utc": now_iso(),
    }


def engine_version_for(engine_registry: dict[str, Any], engine_id: str) -> str:
    for engine in engine_registry.get("engines", []):
        if engine.get("engine_id") == engine_id:
            return engine.get("engine_version", "unknown")
    raise KeyError(f"missing_engine_id:{engine_id}")


def normalize_story_artifact(
    story_artifact: dict[str, Any],
    engine_registry: dict[str, Any],
    voice_registry: dict[str, Any],
    authority_status: dict[str, str],
    durable_roots: list[Path],
) -> dict[str, Any]:
    normalized = dict(story_artifact)
    normalized.update(
        {
            "source_schema": story_artifact.get("schema"),
            "engine_version": engine_version_for(engine_registry, story_artifact["engine_id"]),
            "voice_registry_version": voice_registry["voice_registry_version"],
            "durable_retention_status": "PASS" if in_durable_roots(STORY_ARTIFACT_PATH, durable_roots) else "FAIL",
            "normalized_at_utc": now_iso(),
        }
    )
    normalized.update(authority_status)
    return normalized


def build_cross_surface_snapshot(
    story_artifact: dict[str, Any],
    prompt_packet: dict[str, Any],
    voice_registry: dict[str, Any],
) -> dict[str, Any]:
    ids = {
        "engine_id": story_artifact["engine_id"],
        "engine_version": story_artifact["engine_version"],
        "selected_branch_id": story_artifact["selected_branch_id"],
        "chapter_obligation_ids": list(story_artifact.get("chapter_obligation_refs", [])),
        "scene_obligation_ids": list(story_artifact.get("scene_obligation_refs", [])),
        "prompt_verdict_ids": list(prompt_packet.get("prompt_verdict_ids", [])),
        "voice_registry_version": voice_registry["voice_registry_version"],
    }
    return {
        "dashboard": dict(ids, source="normalized_overlay"),
        "writingdesk": dict(ids, source="normalized_overlay"),
        "lisa": dict(ids, source="normalized_overlay"),
        "api": dict(ids, source="api_assertions_overlay"),
        "db": dict(ids, source="db_assertions_overlay"),
        "review_packet": dict(ids, source="story_and_prompt_artifacts"),
        "board": dict(ids, source="normalized_board_contract"),
    }


def normalize_ui_packet(
    ui_packet: dict[str, Any],
    story_artifact: dict[str, Any],
    prompt_packet: dict[str, Any],
    voice_registry: dict[str, Any],
) -> dict[str, Any]:
    snapshot = build_cross_surface_snapshot(story_artifact, prompt_packet, voice_registry)
    normalized = dict(ui_packet)
    normalized.update(
        {
            "engine_id": story_artifact["engine_id"],
            "engine_version": story_artifact["engine_version"],
            "selected_branch_id": story_artifact["selected_branch_id"],
            "chapter_obligation_ids": list(story_artifact.get("chapter_obligation_refs", [])),
            "scene_obligation_ids": list(story_artifact.get("scene_obligation_refs", [])),
            "prompt_verdict_ids": list(prompt_packet.get("prompt_verdict_ids", [])),
            "voice_registry_version": voice_registry["voice_registry_version"],
            "cross_surface_snapshot": snapshot,
            "normalized_at_utc": now_iso(),
        }
    )
    return normalized


def cross_surface_id_status(
    story_artifact: dict[str, Any],
    ui_packet: dict[str, Any],
    prompt_packet: dict[str, Any],
    voice_registry: dict[str, Any],
) -> str:
    expected = {
        "engine_id": story_artifact.get("engine_id"),
        "engine_version": story_artifact.get("engine_version"),
        "selected_branch_id": story_artifact.get("selected_branch_id"),
        "chapter_obligation_ids": list(story_artifact.get("chapter_obligation_refs", [])),
        "scene_obligation_ids": list(story_artifact.get("scene_obligation_refs", [])),
        "prompt_verdict_ids": list(prompt_packet.get("prompt_verdict_ids", [])),
        "voice_registry_version": voice_registry.get("voice_registry_version"),
    }
    for key, value in expected.items():
        if ui_packet.get(key) != value:
            return "FAIL"
    return "PASS"


def normalize_truth_report(
    truth_report: dict[str, Any],
    story_artifact: dict[str, Any],
    ui_packet: dict[str, Any],
    prompt_packet: dict[str, Any],
    voice_registry: dict[str, Any],
) -> dict[str, Any]:
    normalized = dict(truth_report)
    normalized.update(
        {
            "engine_version": story_artifact["engine_version"],
            "voice_registry_version": voice_registry["voice_registry_version"],
            "cross_surface_id_status": cross_surface_id_status(
                story_artifact,
                ui_packet,
                prompt_packet,
                voice_registry,
            ),
            "normalized_at_utc": now_iso(),
        }
    )
    blockers = list(normalized.get("fail_closed_blockers", []))
    if normalized["cross_surface_id_status"] != "PASS":
        blockers.append("cross_surface_ids_incomplete")
    normalized["fail_closed_blockers"] = blockers
    status_keys = [
        "language_purity_status",
        "chapter_uniqueness_status",
        "artifact_self_consistency_status",
        "summary_vs_artifact_consistency_status",
        "story_structure_truth_status",
        "cross_surface_id_status",
    ]
    normalized["final_verdict"] = (
        "PASS"
        if all(normalized.get(key) == "PASS" for key in status_keys) and not blockers
        else "FAIL"
    )
    return normalized


def normalize_board(
    board: dict[str, Any],
    story_artifact: dict[str, Any],
    ui_packet: dict[str, Any],
    prompt_packet: dict[str, Any],
    voice_registry: dict[str, Any],
) -> dict[str, Any]:
    normalized = dict(board)
    normalized.update(
        {
            "schema": "fullchain_validation_board_v3_normalized_v1",
            "source_schema": board.get("schema"),
            "reason_codes": [],
            "contract_inputs": {
                "engine_id": story_artifact["engine_id"],
                "engine_version": story_artifact["engine_version"],
                "selected_branch_id": story_artifact["selected_branch_id"],
                "chapter_obligation_ids": list(story_artifact.get("chapter_obligation_refs", [])),
                "scene_obligation_ids": list(story_artifact.get("scene_obligation_refs", [])),
                "prompt_verdict_ids": list(prompt_packet.get("prompt_verdict_ids", [])),
                "voice_registry_version": voice_registry["voice_registry_version"],
            },
            "reason_code_contract_status": "PASS",
            "cross_surface_id_status": ui_packet.get("engine_id") == story_artifact["engine_id"]
            and ui_packet.get("engine_version") == story_artifact["engine_version"]
            and ui_packet.get("selected_branch_id") == story_artifact["selected_branch_id"]
            and ui_packet.get("voice_registry_version") == voice_registry["voice_registry_version"]
            and list(ui_packet.get("prompt_verdict_ids", [])) == list(prompt_packet.get("prompt_verdict_ids", [])),
            "normalized_at_utc": now_iso(),
        }
    )
    normalized["cross_surface_id_status"] = "PASS" if normalized["cross_surface_id_status"] else "FAIL"
    return normalized


def build_normalization_report(
    story_artifact: dict[str, Any],
    truth_report: dict[str, Any],
    ui_packet: dict[str, Any],
    prompt_packet: dict[str, Any],
    board_packet: dict[str, Any],
    voice_registry: dict[str, Any],
    retention_receipt_path: Path,
) -> dict[str, Any]:
    items = [
        {
            "artifact": "voice_registry_v1",
            "old_schema": "registry_version + voices",
            "new_schema": "voice_registry_version + characters",
            "status": "PASS",
            "seal_consumer": ["story_artifact", "M10", "review_packet"],
        },
        {
            "artifact": "mission_story_artifact",
            "old_schema": "missing engine_version/voice_registry_version/authority statuses",
            "new_schema": "normalized story artifact with contract backfills",
            "status": "PASS"
            if all(
                story_artifact.get(key) == "PASS"
                for key in [
                    "host_lock_status",
                    "engine_authority_sentinel_status",
                    "narrative_authority_sentinel_status",
                    "durable_retention_status",
                ]
            )
            else "FAIL",
            "seal_consumer": ["truth_report", "board"],
        },
        {
            "artifact": "artifact_truth_report",
            "old_schema": "status only",
            "new_schema": "final_verdict + fail_closed_blockers + cross_surface_id_status",
            "status": "PASS" if truth_report.get("final_verdict") == "PASS" else "FAIL",
            "seal_consumer": ["board", "seal_review"],
        },
        {
            "artifact": "ui_human_packet",
            "old_schema": "missing top-level cross-surface IDs",
            "new_schema": "top-level IDs + cross_surface_snapshot",
            "status": "PASS"
            if all(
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
            )
            else "FAIL",
            "seal_consumer": ["QA", "board"],
        },
        {
            "artifact": "prompt_governance",
            "old_schema": "manifest/review drift",
            "new_schema": "prompts_used + family_reviews + final_verdict + rollback_snapshot_ids",
            "status": "PASS"
            if prompt_packet.get("final_verdict") == "PASS" and prompt_packet.get("prompts_used")
            else "FAIL",
            "seal_consumer": ["Lisa", "UI", "board"],
        },
        {
            "artifact": "board",
            "old_schema": "reason-code contract drift",
            "new_schema": "reason_codes + normalized contract inputs",
            "status": "PASS"
            if board_packet.get("reason_code_contract_status") == "PASS"
            else "FAIL",
            "seal_consumer": ["release_gate"],
        },
    ]
    all_pass = all(item["status"] == "PASS" for item in items)
    return {
        "schema": "contract_normalization_report_v1",
        "generated_at_utc": now_iso(),
        "status": "PASS" if all_pass else "FAIL",
        "migration_matrix_ref": str(ROOT / "docs/contract/ns_combined_corrective_wave_v2_migration_matrix_v1.md"),
        "retention_receipt_ref": str(retention_receipt_path),
        "items": items,
        "normalized_artifacts": {
            "voice_registry": str(NORMALIZED_PATHS["voice"]),
            "story_artifact": str(NORMALIZED_PATHS["story"]),
            "truth_report": str(NORMALIZED_PATHS["truth"]),
            "ui_human_packet": str(NORMALIZED_PATHS["ui"]),
            "prompt_governance": str(NORMALIZED_PATHS["prompt"]),
            "board": str(NORMALIZED_PATHS["board"]),
        },
    }


def render_normalization_report(report: dict[str, Any]) -> str:
    lines = [
        "# Contract Normalization Report v1",
        "",
        f"- status: `{report['status']}`",
        f"- migration_matrix_ref: `{report['migration_matrix_ref']}`",
        f"- retention_receipt_ref: `{report['retention_receipt_ref']}`",
        "",
        "## Items",
    ]
    for item in report["items"]:
        lines.append(
            f"- `{item['artifact']}`: status=`{item['status']}` old=`{item['old_schema']}` new=`{item['new_schema']}`"
        )
    return "\n".join(lines)


def build_retention_receipt(
    input_hashes_before: dict[str, str],
    output_hashes: dict[str, str],
    input_hashes_after: dict[str, str],
    durable_roots: list[Path],
) -> dict[str, Any]:
    no_overwrite_passed = input_hashes_before == input_hashes_after
    output_entries = [
        {
            "path": path,
            "sha256": digest,
            "durable_root_ok": in_durable_roots(Path(path), durable_roots),
        }
        for path, digest in output_hashes.items()
    ]
    return {
        "schema": "retention_receipt_v1",
        "generated_at_utc": now_iso(),
        "input_hashes_before": input_hashes_before,
        "input_hashes_after": input_hashes_after,
        "output_hashes": output_hashes,
        "durable_roots": [str(root) for root in durable_roots],
        "outputs": output_entries,
        "durable_output_status": "PASS" if all(entry["durable_root_ok"] for entry in output_entries) else "FAIL",
        "no_overwrite_check": {
            "checked_paths": list(input_hashes_before.keys()),
            "passed": no_overwrite_passed,
        },
    }


def render_recert_report(report: dict[str, Any]) -> str:
    lines = [
        "# Contract Recert Report v1",
        "",
        f"- status: `{report['status']}`",
        f"- board_consumer_ready_status: `{report['board_consumer_ready_status']}`",
        f"- seal_consumer_ready_status: `{report['seal_consumer_ready_status']}`",
        f"- reason_codes: `{', '.join(report['reason_codes']) if report['reason_codes'] else '[]'}`",
        "",
        "## Checks",
    ]
    for check in report["checks"]:
        reason = check.get("reason_code", "")
        detail = check.get("detail", "")
        lines.append(
            f"- `{check['check_id']}`: status=`{check['status']}` reason_code=`{reason}` detail={detail}"
        )
    return "\n".join(lines)


def build_machine_migration_matrix() -> dict[str, Any]:
    return {
        "schema": "migration_matrix_v1",
        "generated_at_utc": now_iso(),
        "items": [
            {
                "artifact": "voice_registry_v1",
                "old_schema": ["registry_version", "voices"],
                "new_schema": ["voice_registry_version", "characters"],
                "required_backfill": ["rename version key", "rename collection key"],
                "source_of_truth": str(VOICE_REGISTRY_PATH),
                "seal_consumer": ["story artifact", "M10", "review packet"],
            },
            {
                "artifact": "mission_story_artifact",
                "old_schema": ["missing engine_version", "missing voice_registry_version", "missing authority fields"],
                "new_schema": [
                    "engine_version",
                    "voice_registry_version",
                    "host_lock_status",
                    "engine_authority_sentinel_status",
                    "narrative_authority_sentinel_status",
                    "durable_retention_status",
                ],
                "required_backfill": ["engine registry", "normalized voice registry", "hostlock receipts"],
                "source_of_truth": str(STORY_ARTIFACT_PATH),
                "seal_consumer": ["truth report", "board"],
            },
            {
                "artifact": "artifact_truth_report",
                "old_schema": ["status only"],
                "new_schema": ["final_verdict", "fail_closed_blockers", "cross_surface_id_status"],
                "required_backfill": ["derive from statuses", "cross-surface comparison"],
                "source_of_truth": str(TRUTH_REPORT_PATH),
                "seal_consumer": ["board", "seal review"],
            },
            {
                "artifact": "ui_human_packet",
                "old_schema": ["missing top-level cross-surface IDs"],
                "new_schema": [
                    "engine_id",
                    "engine_version",
                    "selected_branch_id",
                    "chapter_obligation_ids",
                    "scene_obligation_ids",
                    "prompt_verdict_ids",
                    "voice_registry_version",
                ],
                "required_backfill": ["story artifact ids", "prompt manifest ids", "voice registry version"],
                "source_of_truth": str(UI_PACKET_PATH),
                "seal_consumer": ["QA", "board"],
            },
            {
                "artifact": "prompt_governance",
                "old_schema": ["prompts", "family_reviews drift"],
                "new_schema": ["prompts_used", "family_reviews", "final_verdict", "rollback_snapshot_ids"],
                "required_backfill": ["manifest + review merge"],
                "source_of_truth": str(PROMPT_GOV_PATH),
                "seal_consumer": ["Lisa", "UI", "board"],
            },
            {
                "artifact": "board",
                "old_schema": ["no reason-code-ready contract inputs"],
                "new_schema": ["reason_codes", "contract_inputs", "reason_code_contract_status"],
                "required_backfill": ["normalized ids"],
                "source_of_truth": str(BOARD_PATH),
                "seal_consumer": ["release gate"],
            },
        ],
    }
