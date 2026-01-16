from __future__ import annotations

import pytest
from fastapi import HTTPException, status

from app.services.advice.advice_audit_logger_v1 import (
    clear_advice_audit_entries_v1,
    list_advice_audit_entries_v1,
    record_advice_audit_v1,
)
from app.services.advice.advice_entry_api_v1 import AdviceEntryRequest, create_advice_entry_v1
from app.services.advice.advice_output_envelope_v1 import build_advice_output_envelope_v1


def test_advice_runtime_smoke_rejects_without_confirm():
    request = AdviceEntryRequest(author_confirmed=False, actor="user-1")
    with pytest.raises(HTTPException) as excinfo:
        create_advice_entry_v1(request)
    assert excinfo.value.status_code == status.HTTP_403_FORBIDDEN


def test_advice_runtime_smoke_accepts_confirmed_and_audits():
    clear_advice_audit_entries_v1()
    request = AdviceEntryRequest(author_confirmed=True, actor="user-2")
    entry = create_advice_entry_v1(request)
    envelope = build_advice_output_envelope_v1(content="建議內容", author_confirmed=True)
    audit = record_advice_audit_v1(request_id=entry.request_id, actor=request.actor or "unknown")

    assert envelope.type == "advice"
    assert envelope.applies_changes is False
    assert audit.request_id == entry.request_id
    assert list_advice_audit_entries_v1()
