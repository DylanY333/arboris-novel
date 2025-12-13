from __future__ import annotations

from typing import Any, Dict, Iterable, List


def _get_field(payload: Any, field: str) -> Any:
    if isinstance(payload, dict):
        return payload.get(field)
    return getattr(payload, field, None)


def _is_missing(value: Any) -> bool:
    if value is None:
        return True
    if isinstance(value, str):
        return not value.strip()
    return False


# No repo-wide issue schema detected; keep minimal deterministic shape.
def _make_issue(code: str, field: str, message: str, severity: str) -> Dict[str, Any]:
    return {"code": code, "field": field, "message": message, "severity": severity}


def _sort_issues(issues: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    return sorted(issues, key=lambda issue: (issue.get("field") or "", issue.get("code") or ""))


def _iter_fields(payload: Any, fields: Iterable[str]) -> List[tuple[str, Any]]:
    return [(field, _get_field(payload, field)) for field in fields]


def _validate_required_strings(asr_request: Any, fields: Iterable[str], errors: List[Dict[str, Any]]) -> None:
    for field, value in _iter_fields(asr_request, fields):
        if _is_missing(value):
            errors.append(_make_issue("missing_required", field, f"{field} is required", "ERROR"))
            continue
        if not isinstance(value, str):
            errors.append(_make_issue("invalid_type", field, f"{field} must be a string", "ERROR"))


def _validate_optional_string(asr_request: Any, field: str, errors: List[Dict[str, Any]]) -> None:
    value = _get_field(asr_request, field)
    if _is_missing(value):
        return
    if not isinstance(value, str):
        errors.append(_make_issue("invalid_type", field, f"{field} must be a string", "ERROR"))


def _validate_stakes(asr_request: Any, errors: List[Dict[str, Any]]) -> None:
    value = _get_field(asr_request, "stakes")
    if _is_missing(value):
        return
    if isinstance(value, bool) or not isinstance(value, (str, int, float)):
        errors.append(_make_issue("invalid_type", "stakes", "stakes must be a string or number", "ERROR"))


def _validate_optional_list(asr_request: Any, field: str, errors: List[Dict[str, Any]]) -> None:
    value = _get_field(asr_request, field)
    if _is_missing(value):
        return
    if not isinstance(value, list):
        errors.append(_make_issue("invalid_type", field, f"{field} must be a list of strings", "ERROR"))
        return
    for item in value:
        if not isinstance(item, str):
            errors.append(_make_issue("invalid_item_type", field, f"{field} items must be strings", "ERROR"))
            break


def validate_asr(asr_request: Any) -> Dict[str, List[Dict[str, Any]]]:
    """
    Read-only validation for AuthorSceneRequest payloads (NS-RAG-016).
    Returns deterministic errors and warnings without mutating the payload.
    """
    errors: List[Dict[str, Any]] = []
    warnings: List[Dict[str, Any]] = []

    # Source of truth: openspec/specs/rag/author_scene_request_spec.md §3–4
    required_fields = ["novel_id", "chapter_id", "scene_type", "intent"]
    _validate_required_strings(asr_request, required_fields, errors)

    for optional_str in ["project_id", "request_id", "tone", "pacing"]:
        _validate_optional_string(asr_request, optional_str, errors)

    _validate_stakes(asr_request, errors)
    _validate_optional_list(asr_request, "focus_characters", errors)
    _validate_optional_list(asr_request, "world_tags", errors)

    work_id = _get_field(asr_request, "work_id")
    if not _is_missing(work_id):
        warnings.append(
            _make_issue("deprecated_alias", "work_id", "work_id is a deprecated alias for novel_id", "WARN")
        )

    return {"errors": _sort_issues(errors), "warnings": _sort_issues(warnings)}
