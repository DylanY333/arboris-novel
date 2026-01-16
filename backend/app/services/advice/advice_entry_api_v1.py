from __future__ import annotations

from dataclasses import dataclass
from uuid import uuid4

from fastapi import HTTPException, status


@dataclass(frozen=True)
class AdviceEntryRequest:
    author_confirmed: bool
    actor: str | None = None


@dataclass(frozen=True)
class AdviceEntryResponse:
    status_code: int
    request_id: str
    actor: str | None = None


def create_advice_entry_v1(request: AdviceEntryRequest) -> AdviceEntryResponse:
    if not request.author_confirmed:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="author_not_confirmed")

    request_id = uuid4().hex
    return AdviceEntryResponse(status_code=status.HTTP_200_OK, request_id=request_id, actor=request.actor)


__all__ = ["AdviceEntryRequest", "AdviceEntryResponse", "create_advice_entry_v1"]
