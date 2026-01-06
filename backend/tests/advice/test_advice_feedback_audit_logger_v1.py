from __future__ import annotations

from app.services.advice.advice_feedback_audit_logger_v1 import (
    clear_advice_feedback_audit_entries_v1,
    list_advice_feedback_audit_entries_v1,
    record_advice_feedback_audit_v1,
)


def test_feedback_audit_logger_records_fields():
    clear_advice_feedback_audit_entries_v1()
    entry = record_advice_feedback_audit_v1(
        event_id="evt-1",
        advice_id="adv-1",
        action="accept",
    )

    assert entry.event_id == "evt-1"
    assert entry.advice_id == "adv-1"
    assert entry.action == "accept"
    assert entry.timestamp

    entries = list_advice_feedback_audit_entries_v1()
    assert len(entries) == 1
