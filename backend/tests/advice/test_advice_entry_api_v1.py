from __future__ import annotations

import pytest
from fastapi import HTTPException, status

from app.services.advice.advice_entry_api_v1 import AdviceEntryRequest, create_advice_entry_v1


def test_advice_entry_requires_confirmation():
    request = AdviceEntryRequest(author_confirmed=False, actor="user-1")
    with pytest.raises(HTTPException) as excinfo:
        create_advice_entry_v1(request)
    assert excinfo.value.status_code == status.HTTP_403_FORBIDDEN


def test_advice_entry_accepts_confirmed():
    request = AdviceEntryRequest(author_confirmed=True, actor="user-2")
    response = create_advice_entry_v1(request)

    assert response.status_code == status.HTTP_200_OK
    assert response.request_id
    assert response.actor == "user-2"
