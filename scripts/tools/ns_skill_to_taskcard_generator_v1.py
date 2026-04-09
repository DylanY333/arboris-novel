#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path


REQUIRED_FIELDS = ("schema", "status", "target", "gaps", "recommendations", "evidence")


def _require_orchestrator() -> bool:
    import os

    if os.environ.get("NS_ORCH_GATE_TOKEN") != "orchestrator_v2":
        print("BLOCKED_BY_ORCHESTRATOR=1")
        return False
    if os.environ.get("NS_ORCH_WAVE_STATUS", "") not in {"READY", "COMPLETE"}:
        print("WAVE_GATE_BLOCKED=1")
        return False
    return True


def _load_report(path: Path) -> dict:
    payload = json.loads(path.read_text(encoding="utf-8"))
    missing = [field for field in REQUIRED_FIELDS if field not in payload]
    if missing:
        raise ValueError(f"missing_required_fields:{','.join(missing)}")
    return payload


def _priority_from_status(status: str) -> str:
    normalized = status.lower()
    if normalized in {"conflicted", "red", "fail"}:
        return "P0"
    if normalized in {"partial", "warning"}:
        return "P1"
    return "P2"


def _gap_type_from_report(schema: str, gaps: list[str]) -> str:
    combined = " ".join([schema, *gaps]).lower()
    if "docker" in combined:
        return "truth_drift"
    if "prompt" in combined:
        return "prompt_drift"
    if any(token in combined for token in ("link", "missing_hop", "pipeline")):
        return "missing_link"
    if "legacy" in combined:
        return "legacy_dependency"
    if "taskmap" in combined:
        return "taskmap_inconsistency"
    return "runtime_gap"


def _target_module(target: str) -> str:
    if "::" in target:
        return target.split("::", 1)[0]
    if ":" in target:
        return target.split(":", 1)[0]
    return target


def _slugify(value: str) -> str:
    cleaned = re.sub(r"[^A-Za-z0-9]+", "-", value).strip("-").upper()
    return cleaned or "UNKNOWN"


def _build_taskcard(payload: dict) -> dict:
    source_skill = str(payload["schema"])
    target = str(payload["target"])
    gaps = [str(item) for item in payload["gaps"]]
    recommendations = [str(item) for item in payload["recommendations"]]
    evidence = [str(item) for item in payload["evidence"]]
    target_module = _target_module(target)
    gap_type = _gap_type_from_report(source_skill, gaps)
    dedupe_key = f"{target_module}::{gap_type}::{target}"
    priority = _priority_from_status(str(payload["status"]))
    task_id = f"AUTO-{_slugify(source_skill)}-{_slugify(target)}-V1"
    scope = evidence
    acceptance_criteria = [
        f"Source skill {source_skill} no longer reports {gap_type} for {target}",
        "Updated draft remains aligned with taskcard ingest contract v1",
    ]
    return {
        "task_id": task_id,
        "title": f"Resolve {gap_type} for {target}",
        "source_skill": source_skill,
        "gap_type": gap_type,
        "target_module": target_module,
        "priority": priority,
        "goal": recommendations[0] if recommendations else f"Address {gap_type} for {target}",
        "why_now": gaps[0] if gaps else f"{source_skill} reported actionable drift for {target}",
        "scope_lock": scope,
        "scope": scope,
        "evidence_refs": evidence,
        "evidence": evidence,
        "acceptance_criteria": acceptance_criteria,
        "dedupe_key": dedupe_key,
    }


def _render_markdown(taskcard: dict) -> str:
    evidence_lines = "\n".join(f"- {item}" for item in taskcard["evidence_refs"])
    scope_lines = "\n".join(f"- {item}" for item in taskcard["scope_lock"])
    acceptance_lines = "\n".join(f"- {item}" for item in taskcard["acceptance_criteria"])
    return (
        f"# {taskcard['task_id']} — {taskcard['title']}\n\n"
        "A｜Goal\n"
        f"- Goal: {taskcard['goal']}\n"
        f"- Source skill: {taskcard['source_skill']}\n"
        f"- Priority: {taskcard['priority']}\n"
        f"- dedupe_key: {taskcard['dedupe_key']}\n\n"
        "B｜Workspace Policy\n"
        "- This is a draft only and must not be admitted to the governed queue directly.\n"
        "- Governed execution remains single-entry through the orchestrator CLI surface.\n\n"
        "C｜Scope Lock\n"
        f"{scope_lines}\n\n"
        "D｜Evidence Command Pack\n"
        f"{evidence_lines}\n\n"
        "E｜Submission Pack\n"
        f"- Why now: {taskcard['why_now']}\n"
        f"- Scope: {', '.join(taskcard['scope'])}\n"
        f"- Evidence: {', '.join(taskcard['evidence'])}\n"
        f"{acceptance_lines}\n"
    )


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Generate taskcard draft from a skill report.")
    parser.add_argument("--input-json", required=True)
    parser.add_argument("--out-json", required=True)
    parser.add_argument("--out-md", required=True)
    return parser.parse_args()


def main() -> int:
    if not _require_orchestrator():
        return 1

    args = parse_args()
    try:
        payload = _load_report(Path(args.input_json))
        taskcard = _build_taskcard(payload)
    except Exception as exc:
        print(f"TASKCARD_GENERATION_OK=false")
        print(f"ERROR={exc}")
        return 1

    Path(args.out_json).write_text(json.dumps(taskcard, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    Path(args.out_md).write_text(_render_markdown(taskcard), encoding="utf-8")
    print("TASKCARD_GENERATION_OK=true")
    print(f"TASK_ID={taskcard['task_id']}")
    print(f"DEDUPE_KEY={taskcard['dedupe_key']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
