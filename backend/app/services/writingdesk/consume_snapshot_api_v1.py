from __future__ import annotations

from typing import Any, Dict

from app.services.writingdesk.consume_snapshot_v1 import read_snapshot_v1


def get_consumed_snapshot(*, snapshot: dict) -> Dict[str, Any]:
    """
    Read-only snapshot consume API entrypoint (v1).
    """
    return read_snapshot_v1(snapshot=snapshot)
