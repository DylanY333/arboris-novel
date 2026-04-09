#!/usr/bin/env python3
"""Prompt audit gate for L2B prompts."""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import List, Set, Tuple


ROOT = Path(__file__).resolve().parents[2]


def read_prompt(path: Path) -> List[str]:
    if not path.is_file():
        raise FileNotFoundError("prompt_not_found")
    return path.read_text(encoding="utf-8").splitlines()


def read_meta(path: Path) -> None:
    if not path.is_file():
        raise FileNotFoundError("meta_not_found")
    with path.open("r", encoding="utf-8") as handle:
        json.load(handle)


def extract_target_file(lines: List[str]) -> List[str]:
    matches = []
    for line in lines:
        if line.startswith("target_file:"):
            matches.append(line.split(":", 1)[1].strip())
    return matches


def validate_target_file(path_value: str) -> str:
    if not path_value:
        raise ValueError("target_file_empty")
    if "," in path_value or any(ch in path_value for ch in "\n\r\t"):
        raise ValueError("target_file_not_singular")
    if path_value.startswith("/"):
        raise ValueError("target_file_not_relative")
    if any(ch.isspace() for ch in path_value):
        raise ValueError("target_file_whitespace")
    target_path = ROOT / path_value
    if not target_path.is_file():
        raise ValueError("target_file_missing")
    return path_value


def audit_prompt(lines: List[str]) -> List[str]:
    failures: List[str] = []

    target_files = extract_target_file(lines)
    if len(target_files) != 1:
        failures.append("target_file_count")
    else:
        try:
            validate_target_file(target_files[0])
        except ValueError as exc:
            failures.append(str(exc))

    gates = {"G0": False, "G1": False, "G2": False, "G3": False}
    for line in lines:
        for gate in gates:
            if line.startswith(f"{gate}:"):
                gates[gate] = True
    missing_gates = [gate for gate, present in gates.items() if not present]
    if missing_gates:
        failures.append("missing_gates")

    scope_lock_present = any(line.strip() == "scope_lock:" for line in lines)
    if not scope_lock_present:
        failures.append("missing_scope_lock")

    allowed_present = False
    forbidden_present = False
    in_scope = False
    for line in lines:
        stripped = line.strip()
        if stripped == "scope_lock:":
            in_scope = True
            continue
        if in_scope and stripped.startswith("target_file:"):
            in_scope = False
        if in_scope and stripped == "allowed_paths:":
            allowed_present = True
        if in_scope and stripped == "forbidden_paths:":
            forbidden_present = True
    if not allowed_present:
        failures.append("missing_allowed_paths")
    if not forbidden_present:
        failures.append("missing_forbidden_paths")

    evidence_present = any(line.strip() == "evidence_requirements:" for line in lines)
    if not evidence_present:
        failures.append("missing_evidence_requirements")
    evidence_items: Set[str] = set()
    if evidence_present:
        for line in lines:
            stripped = line.strip()
            if stripped.startswith("- "):
                evidence_items.add(stripped[2:].strip())
    required_evidence = {"patch_path", "changed_files", "gate_results"}
    if not required_evidence.issubset(evidence_items):
        failures.append("missing_evidence_items")

    return failures


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit L2B prompt for required markers")
    parser.add_argument("--prompt", required=True)
    parser.add_argument("--meta", required=True)
    args = parser.parse_args()

    failures: List[str] = []
    try:
        read_meta(Path(args.meta))
    except Exception as exc:
        failures.append(f"meta_error:{exc}")

    try:
        lines = read_prompt(Path(args.prompt))
        failures.extend(audit_prompt(lines))
    except Exception as exc:
        failures.append(f"prompt_error:{exc}")

    if failures:
        print("PROMPT_AUDIT=FAIL")
        print(f"failure_reason={','.join(sorted(set(failures)))}")
        return 1

    print("PROMPT_AUDIT=PASS")
    print("failure_reason=")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
