from __future__ import annotations

from app.services.advice.advice_category_v1 import validate_advice_category_v1
from app.services.advice.advice_feedback_event_v1 import ALLOWED_ACTIONS


_METRICS: dict[str, dict[str, int]] = {}


def record_feedback_metric_v1(*, category: str | None, action: str) -> None:
    if action not in ALLOWED_ACTIONS:
        raise ValueError("invalid action")
    category_key = validate_advice_category_v1(category) or "uncategorized"
    bucket = _METRICS.setdefault(category_key, {})
    bucket[action] = bucket.get(action, 0) + 1


def snapshot_feedback_metrics_v1() -> dict[str, dict[str, int]]:
    return {category: dict(counts) for category, counts in _METRICS.items()}


def reset_feedback_metrics_v1() -> None:
    _METRICS.clear()


__all__ = [
    "record_feedback_metric_v1",
    "snapshot_feedback_metrics_v1",
    "reset_feedback_metrics_v1",
]
