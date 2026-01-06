from __future__ import annotations

from dataclasses import dataclass
from importlib import import_module
from typing import Callable, Iterable
from uuid import uuid4

from fastapi import HTTPException, status

from app.services.advice.advice_audit_logger_v1 import list_advice_audit_entries_v1
from app.services.advice.advice_category_v1 import validate_advice_category_v1
from app.services.advice.advice_feedback_event_v1 import create_feedback_event_v1
from app.services.advice.advice_feedback_reason_v1 import validate_feedback_reason_v1
from app.services.advice.advice_feedback_metrics_v1 import record_feedback_metric_v1


_AUDIT_FALLBACK: list[dict[str, str]] = []


@dataclass(frozen=True)
class AdviceFeedbackInput:
    advice_id: str
    action: str
    reason: str | None = None
    author_id: str | None = None
    category: str | None = None


def _audit_backend() -> tuple[
    Callable[[str, str, str], None],
    Callable[[], Iterable[dict[str, str]]],
    Callable[[], None],
]:
    try:
        module = import_module("app.services.advice.advice_feedback_audit_logger_v1")
        return (
            module.record_advice_feedback_audit_v1,
            module.list_advice_feedback_audit_entries_v1,
            module.clear_advice_feedback_audit_entries_v1,
        )
    except Exception:
        return (_record_audit_fallback, _list_audit_fallback, _clear_audit_fallback)


def submit_advice_feedback_v1(payload: AdviceFeedbackInput) -> str:
    if not payload.advice_id:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="missing_advice_id")
    if not payload.action:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="missing_action")

    try:
        validate_feedback_reason_v1(payload.reason)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="invalid_reason") from exc

    try:
        validate_advice_category_v1(payload.category)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="invalid_category") from exc

    expected_category = None
    for entry in list_advice_audit_entries_v1():
        if entry.request_id == payload.advice_id and entry.category:
            expected_category = entry.category
            break
    if expected_category and payload.category and expected_category != payload.category:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="category_mismatch")

    try:
        create_feedback_event_v1(
            advice_id=payload.advice_id,
            action=payload.action,
            reason=payload.reason,
            author_id=payload.author_id,
        )
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="invalid_action") from exc

    event_id = uuid4().hex
    record_audit, _, _ = _audit_backend()
    record_audit(event_id, payload.advice_id, payload.action)
    record_feedback_metric_v1(category=payload.category, action=payload.action)
    return event_id


def list_feedback_audit_events_v1() -> list[dict[str, str]]:
    _, list_audit, _ = _audit_backend()
    return list(list_audit())


def clear_feedback_audit_events_v1() -> None:
    _, _, clear_audit = _audit_backend()
    clear_audit()


def _record_audit_fallback(event_id: str, advice_id: str, action: str) -> None:
    _AUDIT_FALLBACK.append(
        {"event_id": event_id, "advice_id": advice_id, "action": action}
    )


def _list_audit_fallback() -> Iterable[dict[str, str]]:
    return list(_AUDIT_FALLBACK)


def _clear_audit_fallback() -> None:
    _AUDIT_FALLBACK.clear()


__all__ = [
    "AdviceFeedbackInput",
    "submit_advice_feedback_v1",
    "list_feedback_audit_events_v1",
    "clear_feedback_audit_events_v1",
]
