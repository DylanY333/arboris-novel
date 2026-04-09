from __future__ import annotations

import hashlib
import json
import re
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
AUDIT_ROOT = Path("/Users/dylanyeh/plane_import/audit/v3")

STORY_LINEAGE_ID = "story-lineage::red-tide-harbor"
TRACK_A_FAMILY_ID = "artifact-family::mission-v5-base"
TRACK_B_FAMILY_ID = "artifact-family::mission-v5-corrective-rollout-v1"
TRACK_B_ROLLOUT_PARENT_REF = TRACK_A_FAMILY_ID
TRACK_B_SUPERSEDES_REF = str(AUDIT_ROOT / "chatgpt_review_packet_v1.json")
TRACK_B_RELEASE_CANDIDATE_REF = TRACK_B_FAMILY_ID


def now_utc() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def read_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def write_markdown(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.rstrip() + "\n", encoding="utf-8")


def sha256_path(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def artifact_record(label: str, path: Path) -> dict[str, str]:
    return {
        "label": label,
        "path": str(path),
        "sha256": sha256_path(path),
    }


def story_heading_count(text: str) -> int:
    return len(re.findall(r"(?m)^# 第\d+章", text))


def story_character_count(text: str) -> int:
    return len(text)


def parse_taipei_timestamp(value: str | None) -> datetime | None:
    if not value:
        return None
    match = re.fullmatch(r"(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}) UTC([+-]\d{2}):(\d{2})", value)
    if not match:
        return None
    stamp, offset_hour, offset_minute = match.groups()
    naive = datetime.strptime(stamp, "%Y-%m-%d %H:%M:%S")
    delta = timedelta(hours=int(offset_hour), minutes=int(offset_minute) if offset_hour.startswith("+") else -int(offset_minute))
    return naive.replace(tzinfo=timezone(delta))


def checkpoint_rerun_required(cutover: dict[str, Any], now: datetime | None = None) -> bool:
    now = now or datetime.now(timezone.utc)
    earliest = parse_taipei_timestamp(cutover.get("timing", {}).get("earliest_possible_pass_taipei"))
    if earliest is None:
        return False
    return cutover.get("result") == "WAIT" and now.astimezone(earliest.tzinfo) >= earliest


def packet_release_readiness(hold_board: dict[str, Any], cutover: dict[str, Any]) -> str:
    return cutover.get("release_readiness") or hold_board.get("release_readiness") or "UNKNOWN"


def governance_completeness(
    truth_report: dict[str, Any],
    qa_review: dict[str, Any],
    ux_packet: dict[str, Any],
    hold_board: dict[str, Any],
    cutover: dict[str, Any],
) -> dict[str, Any]:
    required = {
        "truth_final_verdict": truth_report.get("final_verdict") == "PASS",
        "qa_status": qa_review.get("status") == "PASS",
        "ux_status": ux_packet.get("status") == "PASS",
        "hold_board_present": hold_board.get("release_readiness") == "NO_GO",
        "cutover_present": cutover.get("release_readiness") == "NO_GO",
    }
    missing = [name for name, ok in required.items() if not ok]
    return {
        "status": "PASS" if not missing else "FAIL",
        "checks": required,
        "blockers": missing,
    }


def narrative_completeness(story_artifact: dict[str, Any], story_markdown: str) -> dict[str, Any]:
    declared_word_count = int(story_artifact.get("word_count", 0))
    chapter_count = int(story_artifact.get("chapter_count", 0))
    heading_count = story_heading_count(story_markdown)
    character_count = story_character_count(story_markdown)
    reasons: list[str] = []
    if chapter_count != 15:
        reasons.append(f"chapter_count={chapter_count}")
    if heading_count != 15:
        reasons.append(f"chapter_heading_count={heading_count}")
    if declared_word_count < 15000:
        reasons.append(f"declared_word_count={declared_word_count}")
    if character_count < 15000:
        reasons.append(f"story_character_count={character_count}")
    status = "PROVEN" if not reasons else "UNPROVEN"
    return {
        "status": status,
        "declared_word_count": declared_word_count,
        "chapter_count": chapter_count,
        "chapter_heading_count": heading_count,
        "story_character_count": character_count,
        "reasons": reasons,
        "interpretation": "deliverable metric drift" if reasons else "longform completeness supported",
    }


def packet_freshness_statement(cutover: dict[str, Any], hold_board: dict[str, Any]) -> dict[str, Any]:
    rerun_required = checkpoint_rerun_required(cutover)
    return {
        "generated_at_utc": now_utc(),
        "cutover_checkpoint_path": cutover.get("hold_board_json", ""),
        "cutover_result": cutover.get("result"),
        "hold_board_release_readiness": hold_board.get("release_readiness"),
        "earliest_possible_pass_taipei": cutover.get("timing", {}).get("earliest_possible_pass_taipei"),
        "checkpoint_rerun_required": rerun_required,
        "freshness_status": "RERUN_REQUIRED" if rerun_required else "CURRENT_OR_PREMATURE",
    }


def release_precedence_summary(hold_board_path: Path, cutover_path: Path) -> dict[str, Any]:
    return {
        "rule": "cutover checkpoint > release hold board > truth report > review packet",
        "current_authority": {
            "label": "cutover_checkpoint",
            "path": str(cutover_path),
        },
        "secondary_authority": {
            "label": "release_hold_board",
            "path": str(hold_board_path),
        },
    }


def lineage_binding(
    *,
    artifact_path: Path,
    artifact_kind: str,
    artifact_family_id: str,
    rollout_parent_ref: str | None,
    supersedes_ref: str | None,
    release_candidate_ref: str | None,
) -> dict[str, Any]:
    return {
        "artifact_path": str(artifact_path),
        "artifact_kind": artifact_kind,
        "story_lineage_id": STORY_LINEAGE_ID,
        "artifact_family_id": artifact_family_id,
        "rollout_parent_ref": rollout_parent_ref,
        "supersedes_ref": supersedes_ref,
        "release_candidate_ref": release_candidate_ref,
        "linkage_mode": "canonical_overlay",
    }

