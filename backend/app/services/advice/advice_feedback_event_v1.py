from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone

from app.services.advice.advice_feedback_reason_v1 import validate_feedback_reason_v1

ALLOWED_ACTIONS = {"accept", "reject", "ignore"}


@dataclass(frozen=True)
class AdviceFeedbackEvent:
    advice_id: str
    action: str
    timestamp: str
    reason: str | None = None
    author_id: str | None = None


def create_feedback_event_v1(
    *, advice_id: str, action: str, reason: str | None = None, author_id: str | None = None
) -> AdviceFeedbackEvent:
    if action not in ALLOWED_ACTIONS:
        raise ValueError("invalid action")
    reason = validate_feedback_reason_v1(reason)
    return AdviceFeedbackEvent(
        advice_id=advice_id,
        action=action,
        timestamp=datetime.now(timezone.utc).isoformat(),
        reason=reason,
        author_id=author_id,
    )


__all__ = [
    "AdviceFeedbackEvent",
    "ALLOWED_ACTIONS",
    "create_feedback_event_v1",
]
