#!/usr/bin/env python3
from __future__ import annotations

import json
import time
from pathlib import Path
from typing import List, Optional


WAIT_RECHECK_SECONDS = 300


def _now_iso() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def _next_check_iso() -> str:
    return time.strftime(
        "%Y-%m-%dT%H:%M:%SZ", time.gmtime(time.time() + WAIT_RECHECK_SECONDS)
    )


def build_state(
    request_id: str,
    state: str,
    reasons: Optional[List[str]] = None,
    include_next_check: bool = False,
) -> dict:
    payload = {
        "request_id": request_id,
        "state": state,
        "reasons": reasons or [],
        "updated_at": _now_iso(),
    }
    if include_next_check:
        payload["next_check_at"] = _next_check_iso()
    return payload


def write_state(seal_state_dir: Path, request_id: str, payload: dict) -> Path:
    seal_state_dir.mkdir(parents=True, exist_ok=True)
    path = seal_state_dir / f"{request_id}.json"
    path.write_text(
        json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    return path


def load_state(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))
