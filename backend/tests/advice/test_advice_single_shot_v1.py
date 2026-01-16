from __future__ import annotations

import pytest
from fastapi import HTTPException, status

from app.services.advice.advice_single_shot_guard_v1 import (
    clear_single_shot_state_v1,
    enforce_single_shot_v1,
)


def test_single_shot_blocks_second_request():
    clear_single_shot_state_v1()
    enforce_single_shot_v1("req-1")

    with pytest.raises(HTTPException) as excinfo:
        enforce_single_shot_v1("req-1")
    assert excinfo.value.status_code == status.HTTP_409_CONFLICT
