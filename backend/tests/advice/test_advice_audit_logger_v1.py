from __future__ import annotations

from app.services.advice.advice_audit_logger_v1 import (
    clear_advice_audit_entries_v1,
    list_advice_audit_entries_v1,
    record_advice_audit_v1,
)


def test_advice_audit_entry_records_fields():
    clear_advice_audit_entries_v1()
    entry = record_advice_audit_v1(request_id="req-1", actor="user-1")

    assert entry.request_id == "req-1"
    assert entry.actor == "user-1"
    assert entry.timestamp

    entries = list_advice_audit_entries_v1()
    assert len(entries) == 1
    assert entries[0].request_id == "req-1"
