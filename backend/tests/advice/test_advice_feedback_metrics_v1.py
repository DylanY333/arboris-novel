from __future__ import annotations

import pytest

from app.services.advice.advice_feedback_metrics_v1 import (
    record_feedback_metric_v1,
    reset_feedback_metrics_v1,
    snapshot_feedback_metrics_v1,
)


def test_feedback_metrics_counts_by_category_and_action():
    reset_feedback_metrics_v1()
    record_feedback_metric_v1(category="plot", action="accept")
    record_feedback_metric_v1(category="plot", action="accept")
    record_feedback_metric_v1(category="plot", action="reject")

    snapshot = snapshot_feedback_metrics_v1()
    assert snapshot["plot"]["accept"] == 2
    assert snapshot["plot"]["reject"] == 1


def test_feedback_metrics_rejects_invalid_action():
    reset_feedback_metrics_v1()
    with pytest.raises(ValueError):
        record_feedback_metric_v1(category="plot", action="invalid")
