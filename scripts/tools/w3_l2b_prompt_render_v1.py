#!/usr/bin/env python3
"""Render L2B prompt strictly from SSOT."""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Dict, List, Tuple


ROOT = Path(__file__).resolve().parents[2]
SSOT_PATH = ROOT / "docs" / "mswea" / "contracts" / "w3_prompt_template_ssot_v1.md"


class RenderError(Exception):
    """Raised when prompt render fails."""


def parse_labels(raw: str) -> List[str]:
    if not raw:
        return []
    raw = raw.strip()
    if not raw:
        return []
    if raw.startswith("["):
        try:
            parsed = json.loads(raw)
        except json.JSONDecodeError:
            return [part.strip() for part in raw.split(",") if part.strip()]
        if isinstance(parsed, list):
            return [str(item) for item in parsed]
        return [str(parsed)]
    return [part.strip() for part in raw.split(",") if part.strip()]


def load_ssot() -> Tuple[List[str], List[str], Dict[str, str], List[str]]:
    if not SSOT_PATH.is_file():
        raise RenderError("missing_ssot_file")
    text = SSOT_PATH.read_text(encoding="utf-8")
    if "## target_file" not in text:
        raise RenderError("ssot_missing_target_file")
    if "## scope_lock" not in text:
        raise RenderError("ssot_missing_scope_lock")
    if "## gates" not in text:
        raise RenderError("ssot_missing_gates")
    if "## evidence_requirements" not in text:
        raise RenderError("ssot_missing_evidence_requirements")

    allowed: List[str] = []
    forbidden: List[str] = []
    gates: Dict[str, str] = {}
    evidence: List[str] = []
    section = None
    scope_sub = None

    for line in text.splitlines():
        line_stripped = line.strip()
        if line_stripped.startswith("## "):
            if line_stripped.startswith("## scope_lock"):
                section = "scope"
                scope_sub = None
            elif line_stripped.startswith("## gates"):
                section = "gates"
                scope_sub = None
            elif line_stripped.startswith("## evidence_requirements"):
                section = "evidence"
                scope_sub = None
            else:
                section = None
                scope_sub = None
            continue

        if section == "scope":
            if line_stripped == "allowed_paths:":
                scope_sub = "allowed"
                continue
            if line_stripped == "forbidden_paths:":
                scope_sub = "forbidden"
                continue
            if line_stripped.startswith("- "):
                item = line_stripped[2:].strip()
                if scope_sub == "allowed":
                    allowed.append(item)
                elif scope_sub == "forbidden":
                    forbidden.append(item)
        elif section == "gates":
            match = re.match(r"-\s*(G[0-3]):\s*(.+)", line_stripped)
            if match:
                gates[match.group(1)] = match.group(2).strip()
        elif section == "evidence":
            if line_stripped.startswith("- "):
                evidence.append(line_stripped[2:].strip())

    if not allowed:
        raise RenderError("ssot_missing_allowed_paths")
    if not forbidden:
        raise RenderError("ssot_missing_forbidden_paths")
    for gate in ("G0", "G1", "G2", "G3"):
        if gate not in gates:
            raise RenderError(f"ssot_missing_{gate.lower()}")
    required_evidence = {"patch_path", "changed_files", "gate_results"}
    if not required_evidence.issubset(set(evidence)):
        raise RenderError("ssot_missing_evidence_entries")

    return allowed, forbidden, gates, evidence


def validate_target_file(target_file: str) -> str:
    target_file = target_file.strip()
    if not target_file:
        raise RenderError("missing_target_file")
    if "," in target_file or any(ch in target_file for ch in "\n\r\t"):
        raise RenderError("target_file_not_singular")
    if target_file.startswith("/"):
        raise RenderError("target_file_must_be_relative")
    if any(ch.isspace() for ch in target_file):
        raise RenderError("target_file_contains_whitespace")
    full_path = ROOT / target_file
    if not full_path.is_file():
        raise RenderError("target_file_not_found")
    return target_file


def build_prompt(
    task_id: str,
    plane_wid: str,
    state_name: str,
    labels_raw: str,
    target_file: str,
) -> str:
    allowed, forbidden, gates, evidence = load_ssot()
    target_file = validate_target_file(target_file)
    labels = parse_labels(labels_raw)
    labels_str = ", ".join(labels) if labels else ""

    lines: List[str] = [
        f"Task ID: {task_id}",
        f"Plane WID: {plane_wid}",
        f"Project: {ROOT.name}",
        "Router Route: L2B",
        f"State: {state_name}",
        f"Labels: {labels_str}",
        "",
        f"target_file: {target_file}",
        "",
        "scope_lock:",
        "  allowed_paths:",
    ]
    lines.extend([f"  - {item}" for item in allowed])
    lines.append("  forbidden_paths:")
    lines.extend([f"  - {item}" for item in forbidden])
    lines.append("")
    lines.append(f"G0: {gates['G0']}")
    lines.append(f"G1: {gates['G1']}")
    lines.append(f"G2: {gates['G2']}")
    lines.append(f"G3: {gates['G3']}")
    lines.append("")
    lines.append("evidence_requirements:")
    lines.extend([f"  - {item}" for item in evidence])

    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description="Render L2B prompt from SSOT")
    parser.add_argument("--task-id", required=True)
    parser.add_argument("--plane-wid", default="")
    parser.add_argument("--state", default="")
    parser.add_argument("--labels", default="")
    parser.add_argument("--target-file", required=True)
    parser.add_argument("--out", required=True)
    args = parser.parse_args()

    try:
        prompt = build_prompt(
            task_id=args.task_id,
            plane_wid=args.plane_wid,
            state_name=args.state,
            labels_raw=args.labels,
            target_file=args.target_file,
        )
    except RenderError as exc:
        print(f"RESULT=FAIL reason={exc}")
        return 1

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(prompt, encoding="utf-8")
    print("RESULT=PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
