from __future__ import annotations

from typing import Any, Dict, Mapping


def read_snapshot_v1(*, snapshot: Mapping[str, Any]) -> Dict[str, Any]:
    """
    WritingDesk consume-only snapshot reader (v1).

    - Deterministic: same input -> same output.
    - Read-only: MUST NOT mutate input mapping.
    - MUST NOT invoke PromptEngine / Evaluator.
    """
    required = ["snapshot_id", "snapshot_sha256", "generation_result", "evaluation_preview"]
    missing = [k for k in required if k not in snapshot]
    if missing:
        return {"ok": False, "error": "missing_fields", "missing": missing}

    # Return a stable dict with stable key order (python preserves insertion order)
    return {
        "ok": True,
        "snapshot_id": snapshot["snapshot_id"],
        "snapshot_sha256": snapshot["snapshot_sha256"],
        "generation_result": snapshot["generation_result"],
        "evaluation_preview": snapshot["evaluation_preview"],
    }
