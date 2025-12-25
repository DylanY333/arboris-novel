from __future__ import annotations

from typing import Any, Dict

from app.services.writingdesk.consume_snapshot_api_v1 import get_consumed_snapshot
from app.services.writingdesk.minimal_view_v1 import render_minimal_view
from app.services.writingdesk.snapshot_viewmodel_v1 import build_snapshot_viewmodel


def run_writingdesk_smoke(*, snapshot: dict) -> dict:
    """
    End-to-end smoke (snapshot -> consume api -> viewmodel -> minimal view).
    Read-only, deterministic, no external calls.
    """
    consumed: Dict[str, Any] = get_consumed_snapshot(snapshot=snapshot)
    if not consumed.get("ok", False):
        return {
            "ok": False,
            "view": render_minimal_view(snapshot=snapshot),
            "snapshot_sha256": snapshot.get("snapshot_sha256", None),
        }

    view = render_minimal_view(snapshot=snapshot)
    return {
        "ok": True if view.get("ok", False) else False,
        "view": view,
        "snapshot_sha256": snapshot.get("snapshot_sha256", None),
    }
