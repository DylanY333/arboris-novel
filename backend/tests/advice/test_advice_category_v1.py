from __future__ import annotations

import pytest

from app.services.advice.advice_audit_logger_v1 import (
    clear_advice_audit_entries_v1,
    list_advice_audit_entries_v1,
    record_advice_audit_v1,
)
from app.services.advice.advice_category_v1 import validate_advice_category_v1


def test_advice_category_allows_none():
    assert validate_advice_category_v1(None) is None


def test_advice_category_accepts_allowed():
    assert validate_advice_category_v1("plot") == "plot"


def test_advice_category_rejects_invalid():
    with pytest.raises(ValueError):
        validate_advice_category_v1("unsupported")


def test_advice_audit_records_category_when_provided():
    clear_advice_audit_entries_v1()
    entry = record_advice_audit_v1(request_id="req-1", actor="user-1", category="style")
    assert entry.category == "style"

    entries = list_advice_audit_entries_v1()
    assert entries[0].category == "style"
