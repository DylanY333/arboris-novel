from __future__ import annotations

import pytest

from app.services.advice.advice_feedback_event_v1 import create_feedback_event_v1
from app.services.advice.advice_feedback_reason_v1 import validate_feedback_reason_v1


def test_feedback_reason_accepts_none():
    assert validate_feedback_reason_v1(None) is None


def test_feedback_reason_accepts_allowed_reason():
    assert validate_feedback_reason_v1("clarity") == "clarity"


def test_feedback_reason_rejects_invalid():
    with pytest.raises(ValueError):
        validate_feedback_reason_v1("not-allowed")


def test_feedback_event_uses_reason_allowlist():
    event = create_feedback_event_v1(advice_id="adv-1", action="accept", reason="other")
    assert event.reason == "other"

    with pytest.raises(ValueError):
        create_feedback_event_v1(advice_id="adv-1", action="accept", reason="invalid")
