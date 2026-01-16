from __future__ import annotations


ALLOWED_FEEDBACK_REASONS = {
    "clarity",
    "accuracy",
    "tone",
    "other",
}


def validate_feedback_reason_v1(reason: str | None) -> str | None:
    if reason is None:
        return None
    if reason not in ALLOWED_FEEDBACK_REASONS:
        raise ValueError("invalid reason")
    return reason


__all__ = ["ALLOWED_FEEDBACK_REASONS", "validate_feedback_reason_v1"]
