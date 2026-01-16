from __future__ import annotations

import pytest
from fastapi import HTTPException, status

from app.services.advice.advice_cooldown_v1 import clear_cooldown_state_v1, enforce_cooldown_v1


def test_cooldown_blocks_when_active():
    clear_cooldown_state_v1()
    enforce_cooldown_v1(actor="user-1", cooldown_seconds=60, now=100.0)

    with pytest.raises(HTTPException) as excinfo:
        enforce_cooldown_v1(actor="user-1", cooldown_seconds=60, now=120.0)
    assert excinfo.value.status_code == status.HTTP_429_TOO_MANY_REQUESTS


def test_cooldown_allows_after_window():
    clear_cooldown_state_v1()
    enforce_cooldown_v1(actor="user-2", cooldown_seconds=60, now=100.0)
    enforce_cooldown_v1(actor="user-2", cooldown_seconds=60, now=161.0)
