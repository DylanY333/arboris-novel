from __future__ import annotations

from typing import Any, Dict, List

from app.services.writingdesk.snapshot_viewmodel_v1 import build_snapshot_viewmodel


def render_minimal_view(*, snapshot: dict) -> dict:
    """
    Minimal visible JSON view (deterministic, read-only).
    Not a web UI.
    """
    vm: Dict[str, Any] = build_snapshot_viewmodel(snapshot=snapshot)

    if not vm.get("ok", False):
        return {
            "ok": False,
            "header": {"snapshot_id": None, "snapshot_sha256": None},
            "sections": [],
            "error": dict(vm),
        }

    header = vm["header"]
    sections: List[Dict[str, Any]] = [
        {"name": "generation_result", "data": vm["content"]["generation_result"]},
        {"name": "evaluation_preview", "data": vm["evaluation"]["preview"]},
    ]

    return {
        "ok": True,
        "header": {
            "snapshot_id": header["snapshot_id"],
            "snapshot_sha256": header["snapshot_sha256"],
        },
        "sections": sections,
    }
