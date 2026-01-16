from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone


@dataclass(frozen=True)
class AdviceFeedbackAuditEntry:
    event_id: str
    advice_id: str
    action: str
    timestamp: str


_AUDIT_LOG: list[AdviceFeedbackAuditEntry] = []


def record_advice_feedback_audit_v1(event_id: str, advice_id: str, action: str) -> AdviceFeedbackAuditEntry:
    entry = AdviceFeedbackAuditEntry(
        event_id=event_id,
        advice_id=advice_id,
        action=action,
        timestamp=datetime.now(timezone.utc).isoformat(),
    )
    _AUDIT_LOG.append(entry)
    return entry


def list_advice_feedback_audit_entries_v1() -> list[AdviceFeedbackAuditEntry]:
    return list(_AUDIT_LOG)


def clear_advice_feedback_audit_entries_v1() -> None:
    _AUDIT_LOG.clear()


__all__ = [
    "AdviceFeedbackAuditEntry",
    "record_advice_feedback_audit_v1",
    "list_advice_feedback_audit_entries_v1",
    "clear_advice_feedback_audit_entries_v1",
]
