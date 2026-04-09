from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


AUDIT_ROOT = Path("/Users/dylanyeh/plane_import/audit/v3")
RUNJSON_EVIDENCE_REPORT_JSON = AUDIT_ROOT / "executable_evidence_capture_report_v1.json"
RUNJSON_EVIDENCE_REPORT_MD = AUDIT_ROOT / "executable_evidence_capture_report_v1.md"
TRUTH_SEAL_ALIGNMENT_JSON = AUDIT_ROOT / "truth_seal_alignment_report_v1.json"
TRUTH_SEAL_ALIGNMENT_MD = AUDIT_ROOT / "truth_seal_alignment_report_v1.md"
HOLD_BOARD_PATH = AUDIT_ROOT / "novel_system_release_hold_board_v2.json"
CUTOVER_PATH = AUDIT_ROOT / "novel_system_cutover_checkpoint_v2.json"

AUDITED_TASK_IDS = [
    "NS-CORRECTIVE-ROLLOUT-15K-001-IMPL-v1",
    "QA-NS-ROLLOUT-15K-001-IMPL-v1",
    "NS-REVIEWPACK-ROLLOUT-REFRESH-001-IMPL-v1",
    "QA-NS-RELEASE-TRUTH-RECERT-001-IMPL-v1",
]


def now_utc() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def read_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, payload: dict[str, Any]) -> None:
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def write_markdown(path: Path, text: str) -> None:
    path.write_text(text.rstrip() + "\n", encoding="utf-8")


def task_dir(task_id: str) -> Path:
    return AUDIT_ROOT / task_id


def is_guard_only_command(cmd: str) -> bool:
    return "maca_chatgpt_review_pack_task_guard_v1.sh" in cmd


def has_executable_verification(cmd: str) -> bool:
    if is_guard_only_command(cmd):
        return False
    tokens = ("pytest", "scripts/tools/", ".venv/bin/python")
    return any(token in cmd for token in tokens)


def load_task_evidence(task_id: str) -> dict[str, Any]:
    root = task_dir(task_id)
    run_path = root / f"{task_id}_run.json"
    gate_path = root / f"{task_id}_final_outputs_gate.json"
    seal_path = root / f"{task_id}_seal_result.json"
    proof_path = root / f"{task_id}_proof.md"
    command_log_path = root / f"{task_id}_command.log"

    run = read_json(run_path)
    gate = read_json(gate_path)
    seal = read_json(seal_path)

    commands = run.get("commands") or run.get("command_list") or []
    command_strings = [str(row.get("cmd", "")) for row in commands]
    non_guard = [cmd for cmd in command_strings if cmd and not is_guard_only_command(cmd)]
    executable = [cmd for cmd in non_guard if has_executable_verification(cmd)]

    return {
        "task_id": task_id,
        "run_path": str(run_path),
        "proof_path": str(proof_path),
        "command_log_path": str(command_log_path),
        "final_outputs_gate_path": str(gate_path),
        "seal_result_path": str(seal_path),
        "mechanical_sealed": gate.get("status") == "PASS" and seal.get("comment_status") == 201 and seal.get("state_status") == 200,
        "run_result": run.get("result"),
        "command_count": len(command_strings),
        "guard_only": len(command_strings) > 0 and len(non_guard) == 0,
        "non_guard_command_count": len(non_guard),
        "has_executable_verification": len(executable) > 0,
        "commands": command_strings,
    }


def landing_level(row: dict[str, Any]) -> tuple[str, str]:
    if row["command_count"] == 0:
        return "Missing test", "missing_run_commands"
    if row["guard_only"]:
        return "Partial", "run_json_guard_only"
    if row["has_executable_verification"] and row["run_result"] == "PASS":
        return "Implemented", ""
    if row["non_guard_command_count"] > 0:
        return "Partial", "non_guard_commands_without_verifier"
    return "Spec-only", "non_executable_command_profile"


def release_hold_summary() -> dict[str, Any]:
    hold = read_json(HOLD_BOARD_PATH)
    cutover = read_json(CUTOVER_PATH)
    return {
        "release_hold_status": hold.get("release_hold_truth", {}).get("status"),
        "release_hold_reason_codes": hold.get("release_hold_truth", {}).get("reason_codes", []),
        "cutover_result": cutover.get("result"),
        "release_readiness": cutover.get("release_readiness"),
        "time_gate_allow": cutover.get("time_gate", {}).get("allow"),
    }
