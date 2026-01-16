from __future__ import annotations

from fastapi import HTTPException, status


_USED_REQUEST_IDS: set[str] = set()


def enforce_single_shot_v1(request_id: str) -> None:
    if request_id in _USED_REQUEST_IDS:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="advice_already_issued")
    _USED_REQUEST_IDS.add(request_id)


def clear_single_shot_state_v1() -> None:
    _USED_REQUEST_IDS.clear()


__all__ = ["enforce_single_shot_v1", "clear_single_shot_state_v1"]
