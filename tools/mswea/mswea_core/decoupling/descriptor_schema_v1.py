from __future__ import annotations

import json
import re
from typing import List, Tuple


REQUIRED_FIELDS = (
    "descriptor_id",
    "source_agent",
    "task_id",
    "intent_summary",
    "execution_class",
    "risk_level",
    "constraints",
    "content_hash",
)

EXECUTION_CLASSES = {"build", "test", "merge", "deploy", "maintenance"}
RISK_LEVELS = {"low", "medium", "high"}

COMMAND_PATTERNS = (
    r"\bgit\s+(merge|checkout|push|reset|rebase|commit)\b",
    r"\b(rm|mv|chmod|chown)\b",
    r"\bsudo\b",
    r"\|",
    r"\>\>?",
    r"\<",
    r"\$\([^\n]+\)",
    r"`[^\n]+`",
)


def _scan_for_commands(value: str) -> List[str]:
    matches = []
    for pattern in COMMAND_PATTERNS:
        if re.search(pattern, value, flags=re.IGNORECASE):
            matches.append(pattern)
    return matches


def _flatten_strings(payload: object) -> List[str]:
    if isinstance(payload, str):
        return [payload]
    if isinstance(payload, dict):
        values: List[str] = []
        for item in payload.values():
            values.extend(_flatten_strings(item))
        return values
    if isinstance(payload, list):
        values = []
        for item in payload:
            values.extend(_flatten_strings(item))
        return values
    return []


def validate_descriptor(payload: dict) -> Tuple[bool, List[str]]:
    errors: List[str] = []
    if not isinstance(payload, dict):
        return False, ["descriptor must be an object"]

    for field in REQUIRED_FIELDS:
        if field not in payload:
            errors.append(f"missing_field:{field}")

    if errors:
        return False, errors

    for field in ("descriptor_id", "source_agent", "task_id", "intent_summary", "content_hash"):
        if not isinstance(payload.get(field), str) or not payload.get(field):
            errors.append(f"invalid:{field}")

    if payload.get("execution_class") not in EXECUTION_CLASSES:
        errors.append("invalid:execution_class")
    if payload.get("risk_level") not in RISK_LEVELS:
        errors.append("invalid:risk_level")

    constraints = payload.get("constraints")
    if not isinstance(constraints, dict):
        errors.append("invalid:constraints")
    else:
        allowed = constraints.get("allowed_branches")
        if allowed is not None and not isinstance(allowed, list):
            errors.append("invalid:constraints.allowed_branches")
        window = constraints.get("apply_window")
        if window is not None and not isinstance(window, str):
            errors.append("invalid:constraints.apply_window")

    for value in _flatten_strings(payload):
        matches = _scan_for_commands(value)
        if matches:
            errors.append("command_pattern_detected")
            break

    return len(errors) == 0, errors


def load_descriptor(path: str) -> dict:
    return json.loads(open(path, "r", encoding="utf-8").read())
