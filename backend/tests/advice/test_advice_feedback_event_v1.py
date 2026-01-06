from __future__ import annotations

import pytest

from app.services.advice.advice_feedback_event_v1 import (
    ALLOWED_ACTIONS,
    create_feedback_event_v1,
)


def test_feedback_event_accepts_allowed_actions():
    event = create_feedback_event_v1(advice_id="adv-1", action="accept", reason=None)
    assert event.advice_id == "adv-1"
    assert event.action in ALLOWED_ACTIONS
    assert event.timestamp
    assert event.reason is None


def test_feedback_event_rejects_invalid_action():
    with pytest.raises(ValueError):
        create_feedback_event_v1(advice_id="adv-1", action="unsupported")
