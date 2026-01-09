#!/usr/bin/env python3
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List, Optional

from tools.mswea.mswea_core.roadmap.closeout_hook_advance_task_v1 import (
    advance_task_status,
)
from tools.mswea.mswea_core.roadmap.closeout_hook_update_ledger_v1 import (
    update_roadmap_after_closeout,
)


VALID_STATES = {"PASS", "FAIL", "BLOCKED", "ASSUMPTION_BREAK"}


def _read_json(path: Path) -> Dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _write_json(path: Path, payload: Dict[str, Any]) -> None:
    path.write_text(
        json.dumps(payload, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )


def _relative_ref(job_dir: Path, path: Path) -> str:
    if path.is_file():
        return str(path.relative_to(job_dir))
    return ""


def _parse_next_steps(pack_md: str) -> List[str]:
    lines = pack_md.splitlines()
    steps: List[str] = []
    in_section = False
    for line in lines:
        if line.strip() == "## Next steps":
            in_section = True
            continue
        if in_section and line.startswith("## "):
            break
        if in_section and line.strip().startswith("- "):
            steps.append(line.strip()[2:])
    return steps


def _parse_summary_bullets(pack_summary_md: str) -> List[str]:
    bullets: List[str] = []
    for line in pack_summary_md.splitlines():
        if line.strip().startswith("- "):
            bullets.append(line.strip()[2:])
    return bullets


def _ensure_list(value: Any) -> List[str]:
    if isinstance(value, list):
        return [str(item) for item in value]
    return []


def _summarize_exception(err: Exception) -> str:
    message = str(err).strip().replace("\n", " ")
    if not message:
        message = err.__class__.__name__
    return message[:200]


def _resolve_repo_root(job_path: Path) -> Path:
    parts = job_path.resolve().parts
    if "artifacts" in parts:
        idx = parts.index("artifacts")
        if idx > 0:
            return Path(*parts[:idx])
    return Path.cwd()


def generate_closeout(job_dir: str) -> Dict[str, Any]:
    job_path = Path(job_dir)
    if not job_path.exists():
        raise ValueError(f"job_dir not found: {job_dir}")

    policy_dir = job_path / "policy_pack"
    pack_index_path = policy_dir / "pack_index.json"
    pack_md_path = policy_dir / "pack.md"
    pack_summary_path = policy_dir / "pack_summary.md"

    if not pack_index_path.is_file() or not pack_md_path.is_file():
        raise ValueError("policy pack inputs missing")

    pack_index = _read_json(pack_index_path)
    pack_md_text = pack_md_path.read_text(encoding="utf-8")
    pack_summary_text = ""
    if pack_summary_path.is_file():
        pack_summary_text = pack_summary_path.read_text(encoding="utf-8")

    job_id = str(pack_index.get("job_id", job_path.name))
    task_id = str(pack_index.get("task_id", ""))
    result = str(pack_index.get("state", "FAIL"))
    if result not in VALID_STATES:
        result = "FAIL"

    blockers = _ensure_list(pack_index.get("blockers"))
    assumptions = _ensure_list(pack_index.get("assumptions_triggered"))

    next_steps = _parse_next_steps(pack_md_text)
    if not next_steps:
        if result == "FAIL":
            next_steps = ["Inspect failure cause in policy pack"]
        elif result == "BLOCKED":
            next_steps = ["Resolve blocker and rerun"]
        elif result == "ASSUMPTION_BREAK":
            next_steps = ["Human decision required"]
        else:
            next_steps = ["No action required"]

    evidence_refs = {
        "policy_pack_index": _relative_ref(job_path, pack_index_path),
        "policy_pack_md": _relative_ref(job_path, pack_md_path),
        "policy_pack_summary_md": _relative_ref(job_path, pack_summary_path),
    }

    closeout_dir = job_path / "closeout"
    closeout_dir.mkdir(parents=True, exist_ok=True)

    closeout_json = {
        "schema_version": "closeout_v1",
        "job_id": job_id,
        "task_id": task_id,
        "result": result,
        "decision_required": result != "PASS",
        "blockers": blockers,
        "assumptions_triggered": assumptions,
        "evidence_refs": evidence_refs,
        "recommended_actions": next_steps[:5],
    }

    _write_json(closeout_dir / "closeout.json", closeout_json)

    why_bullets = _parse_summary_bullets(pack_summary_text)
    if not why_bullets:
        if blockers:
            why_bullets = [f"Blocked by: {', '.join(blockers)}"]
        else:
            why_bullets = [f"Result state: {result}"]

    closeout_lines = [
        "# Closeout Report v1",
        "",
        "## Job",
        f"JOB_ID={job_id}",
        f"TASK_ID={task_id}",
        "",
        "## Result",
        f"RESULT={result}",
        f"DECISION_REQUIRED={'YES' if result != 'PASS' else 'NO'}",
        "",
        "## Why (1–3 bullets max)",
    ]
    for bullet in why_bullets[:3]:
        closeout_lines.append(f"- {bullet}")

    closeout_lines.extend(
        [
            "",
            "## Evidence",
            "- policy_pack/pack_index.json",
            "- policy_pack/pack.md",
        ]
    )
    if pack_summary_path.is_file():
        closeout_lines.append("- policy_pack/pack_summary.md")

    closeout_lines.extend(["", "## Recommended Next Actions"])
    for action in next_steps[:5]:
        closeout_lines.append(f"- {action}")

    closeout_md_path = closeout_dir / "closeout.md"
    closeout_md_path.write_text(
        "\n".join(closeout_lines) + "\n",
        encoding="utf-8",
    )

    roadmap_status = "PASS"
    roadmap_reason: Optional[str] = None
    repo_root = _resolve_repo_root(job_path)
    try:
        update_roadmap_after_closeout(job_dir, base_dir=repo_root)
    except Exception as exc:  # pragma: no cover - best-effort hook
        roadmap_status = "FAIL"
        roadmap_reason = _summarize_exception(exc)

    try:
        advance_task_status(job_dir, base_dir=repo_root)
    except Exception as exc:  # pragma: no cover - best-effort hook
        roadmap_status = "FAIL"
        if roadmap_reason:
            roadmap_reason = f"{roadmap_reason}; {_summarize_exception(exc)}"
        else:
            roadmap_reason = _summarize_exception(exc)

    roadmap_lines = [f"ROADMAP_UPDATE={roadmap_status}"]
    if roadmap_reason:
        roadmap_lines.append(f"ROADMAP_UPDATE_REASON={roadmap_reason}")

    weekly_report = repo_root / "artifacts" / "mswea" / "weekly" / "weekly_report_v1.md"
    if weekly_report.is_file():
        weekly_lines = [
            "WEEKLY_REPORT_PATH=artifacts/mswea/weekly/weekly_report_v1.md",
            "WEEKLY_REPORT_STATUS=PASS",
        ]
    else:
        weekly_lines = [
            "WEEKLY_REPORT_PATH=",
            "WEEKLY_REPORT_STATUS=BLOCKED",
            "NEXT_STEP=run_mswea_weekly_report_v1",
        ]

    closeout_md_path.write_text(
        "\n".join(closeout_lines + [""] + roadmap_lines + weekly_lines) + "\n",
        encoding="utf-8",
    )

    return closeout_json
