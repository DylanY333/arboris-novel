from __future__ import annotations

from typing import Any, Dict

from app.services.writingdesk.consume_snapshot_api_v1 import get_consumed_snapshot


def build_snapshot_viewmodel(*, snapshot: dict) -> dict:
    """
    Pure deterministic viewmodel builder.
    - No business logic
    - Read-only
    - UI-ready stable shape
    """
    consumed: Dict[str, Any] = get_consumed_snapshot(snapshot=snapshot)

    if not consumed.get("ok", False):
        # Wrap error as-is (no translation, no throw)
        return {"ok": False, "error": dict(consumed)}

    return {
        "ok": True,
        "header": {
            "snapshot_id": consumed["snapshot_id"],
            "snapshot_sha256": consumed["snapshot_sha256"],
        },
        "content": {"generation_result": consumed["generation_result"]},
        "evaluation": {"preview": consumed["evaluation_preview"]},
    }
