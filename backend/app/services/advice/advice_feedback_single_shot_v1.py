from __future__ import annotations

from fastapi import HTTPException, status


_USED_KEYS: set[tuple[str, str]] = set()


def enforce_feedback_single_shot_v1(*, advice_id: str, author_id: str) -> None:
    key = (advice_id, author_id)
    if key in _USED_KEYS:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="feedback_already_recorded")
    _USED_KEYS.add(key)


def clear_feedback_single_shot_state_v1() -> None:
    _USED_KEYS.clear()


__all__ = ["enforce_feedback_single_shot_v1", "clear_feedback_single_shot_state_v1"]
