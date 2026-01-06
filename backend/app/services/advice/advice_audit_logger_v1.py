from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone

from app.services.advice.advice_category_v1 import validate_advice_category_v1


@dataclass(frozen=True)
class AdviceAuditEntry:
    request_id: str
    actor: str
    timestamp: str
    category: str | None = None


_AUDIT_LOG: list[AdviceAuditEntry] = []


def record_advice_audit_v1(*, request_id: str, actor: str, category: str | None = None) -> AdviceAuditEntry:
    category = validate_advice_category_v1(category)
    entry = AdviceAuditEntry(
        request_id=request_id,
        actor=actor,
        timestamp=datetime.now(timezone.utc).isoformat(),
        category=category,
    )
    _AUDIT_LOG.append(entry)
    return entry


def list_advice_audit_entries_v1() -> list[AdviceAuditEntry]:
    return list(_AUDIT_LOG)


def clear_advice_audit_entries_v1() -> None:
    _AUDIT_LOG.clear()


__all__ = [
    "AdviceAuditEntry",
    "record_advice_audit_v1",
    "list_advice_audit_entries_v1",
    "clear_advice_audit_entries_v1",
]
