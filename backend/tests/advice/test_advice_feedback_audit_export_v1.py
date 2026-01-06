from __future__ import annotations

import json

import pytest

from app.services.advice.advice_feedback_audit_export_v1 import export_feedback_audit_v1
from app.services.advice.advice_feedback_audit_logger_v1 import (
    clear_advice_feedback_audit_entries_v1,
    record_advice_feedback_audit_v1,
)


def test_feedback_audit_export_jsonl():
    clear_advice_feedback_audit_entries_v1()
    record_advice_feedback_audit_v1(event_id="evt-1", advice_id="adv-1", action="accept")
    output = export_feedback_audit_v1()
    assert "evt-1" in output
    assert "adv-1" in output


def test_feedback_audit_export_json():
    clear_advice_feedback_audit_entries_v1()
    record_advice_feedback_audit_v1(event_id="evt-2", advice_id="adv-2", action="reject")
    output = export_feedback_audit_v1(format="json")
    payload = json.loads(output)
    assert payload[0]["event_id"] == "evt-2"


def test_feedback_audit_export_rejects_format():
    with pytest.raises(ValueError):
        export_feedback_audit_v1(format="csv")
