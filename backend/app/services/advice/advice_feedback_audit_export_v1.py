from __future__ import annotations

import json

from app.services.advice.advice_feedback_audit_logger_v1 import (
    list_advice_feedback_audit_entries_v1,
)


def export_feedback_audit_v1(*, format: str = "jsonl") -> str:
    entries = [
        {
            "event_id": entry.event_id,
            "advice_id": entry.advice_id,
            "action": entry.action,
            "timestamp": entry.timestamp,
        }
        for entry in list_advice_feedback_audit_entries_v1()
    ]
    if format == "json":
        return json.dumps(entries)
    if format == "jsonl":
        return "\n".join(json.dumps(entry) for entry in entries) + ("\n" if entries else "")
    raise ValueError("unsupported format")


__all__ = ["export_feedback_audit_v1"]
