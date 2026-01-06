from __future__ import annotations

import pytest
from fastapi import HTTPException, status

from app.services.advice.advice_feedback_single_shot_v1 import (
    clear_feedback_single_shot_state_v1,
    enforce_feedback_single_shot_v1,
)


def test_feedback_single_shot_blocks_second_attempt():
    clear_feedback_single_shot_state_v1()
    enforce_feedback_single_shot_v1(advice_id="adv-1", author_id="user-1")

    with pytest.raises(HTTPException) as excinfo:
        enforce_feedback_single_shot_v1(advice_id="adv-1", author_id="user-1")
    assert excinfo.value.status_code == status.HTTP_409_CONFLICT
