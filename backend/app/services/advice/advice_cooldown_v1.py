from __future__ import annotations

import time

from fastapi import HTTPException, status


_LAST_REQUEST_AT: dict[str, float] = {}


def enforce_cooldown_v1(*, actor: str, cooldown_seconds: int, now: float | None = None) -> None:
    current = time.time() if now is None else now
    last = _LAST_REQUEST_AT.get(actor)
    if last is not None and current - last < cooldown_seconds:
        raise HTTPException(status_code=status.HTTP_429_TOO_MANY_REQUESTS, detail="advice_cooldown_active")
    _LAST_REQUEST_AT[actor] = current


def clear_cooldown_state_v1() -> None:
    _LAST_REQUEST_AT.clear()


__all__ = ["enforce_cooldown_v1", "clear_cooldown_state_v1"]
