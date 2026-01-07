#!/usr/bin/env python3
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List


VALID_STATES = {"PASS", "FAIL", "BLOCKED", "ASSUMPTION_BREAK"}


def _read_json(path: Path) -> Dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _safe_json(path: Path) -> Dict[str, Any]:
    if path.is_file():
        return _read_json(path)
    return {}


def _relative_ref(job_dir: Path, path: Path) -> str:
    if path.is_file():
        return str(path.relative_to(job_dir))
    return ""


def _normalize_state(value: Any) -> str:
    if isinstance(value, str) and value in VALID_STATES:
        return value
    return ""


def _ensure_list(value: Any) -> List[str]:
    if isinstance(value, list):
        return [str(item) for item in value]
    return []


def _exit_code(value: Any) -> int:
    try:
        return int(value)
    except (TypeError, ValueError):
        return -1


def _write_json(path: Path, payload: Dict[str, Any]) -> None:
    path.write_text(
        json.dumps(payload, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )


def _pack_md(
    job_id: str,
    task_id: str,
    state: str,
    evidence_refs: Dict[str, str],
    next_steps: List[str],
) -> str:
    lines = [
        "Policy Pack v1",
        f"JOB_ID={job_id}, TASK_ID={task_id}",
        f"RESULT={state}",
        "",
        "## Evidence refs",
    ]
    for key in (
        "status_json",
        "handoff_json",
        "evidence_stdout",
        "changes_patch",
        "run_summary_json",
        "run_summary_md",
    ):
        ref = evidence_refs.get(key, "")
        if ref:
            lines.append(f"- {ref}")
    if lines[-1] == "## Evidence refs":
        lines.append("- (none)")

    lines.extend(["", "## Next steps"])
    if next_steps:
        for item in next_steps[:5]:
            lines.append(f"- {item}")
    else:
        lines.append("- Review policy pack artifacts")

    return "\n".join(lines) + "\n"


def _pack_summary_md(state: str, blockers: List[str], next_steps: List[str]) -> str:
    lines = [f"RESULT={state}", ""]
    if state == "PASS":
        bullets = [
            "- Completed with PASS state",
            "- Evidence refs are available in the policy pack",
            "- No human action required",
        ]
    elif state == "BLOCKED" and blockers:
        bullets = [
            f"- Blocked by: {', '.join(blockers)}",
            "- Resolve blocker and rerun",
        ]
    else:
        bullets = [
            f"- Result state: {state}",
            "- Review evidence refs for details",
        ]
        if next_steps:
            bullets.append(f"- Next: {next_steps[0]}")
        else:
            bullets.append("- Next: inspect policy pack outputs")
    lines.extend(bullets[:3])
    return "\n".join(lines) + "\n"


def compile_policy_pack(job_dir: str) -> Dict[str, Any]:
    job_path = Path(job_dir)
    if not job_path.exists():
        raise ValueError(f"job_dir not found: {job_dir}")

    policy_dir = job_path / "policy_pack"
    policy_dir.mkdir(parents=True, exist_ok=True)

    status_path = job_path / "status.json"
    handoff_path = job_path / "handoff.json"
    stdout_path = job_path / "evidence.stdout"
    changes_path = job_path / "changes.cached.patch"
    run_summary_json = policy_dir / "run_summary.json"
    run_summary_md = policy_dir / "run_summary.md"

    status = _safe_json(status_path)
    handoff = _safe_json(handoff_path)

    job_id = str(handoff.get("job_id") or status.get("job_id") or job_path.name)
    task_id = str(handoff.get("task_id") or "")

    state = _normalize_state(status.get("state"))
    if not state:
        state = _normalize_state(handoff.get("state"))
    if not state:
        state = "FAIL"

    exit_code = _exit_code(status.get("exit_code", status.get("code", -1)))
    blockers = sorted(_ensure_list(handoff.get("blockers")))
    assumptions = sorted(_ensure_list(handoff.get("assumptions_triggered")))
    next_steps = _ensure_list(handoff.get("next_steps"))

    evidence_refs = {
        "status_json": _relative_ref(job_path, status_path),
        "handoff_json": _relative_ref(job_path, handoff_path),
        "evidence_stdout": _relative_ref(job_path, stdout_path),
        "changes_patch": _relative_ref(job_path, changes_path),
        "run_summary_json": _relative_ref(job_path, run_summary_json),
        "run_summary_md": _relative_ref(job_path, run_summary_md),
    }

    pack_index_path = policy_dir / "pack_index.json"
    pack_md_path = policy_dir / "pack.md"
    pack_summary_path = policy_dir / "pack_summary.md"

    generated_files = {
        "pack_index_json": str(pack_index_path.relative_to(job_path)),
        "pack_md": str(pack_md_path.relative_to(job_path)),
        "pack_summary_md": str(pack_summary_path.relative_to(job_path)),
    }

    pack_index = {
        "schema_version": "policy_pack_v1",
        "job_id": job_id,
        "task_id": task_id,
        "state": state,
        "exit_code": exit_code,
        "blockers": blockers,
        "assumptions_triggered": assumptions,
        "evidence_refs": evidence_refs,
        "generated_files": generated_files,
    }

    _write_json(pack_index_path, pack_index)
    pack_md_path.write_text(
        _pack_md(job_id, task_id, state, evidence_refs, next_steps),
        encoding="utf-8",
    )
    pack_summary_path.write_text(
        _pack_summary_md(state, blockers, next_steps),
        encoding="utf-8",
    )

    return pack_index
