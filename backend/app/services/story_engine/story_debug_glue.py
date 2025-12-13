from __future__ import annotations

from copy import deepcopy
from datetime import datetime
from typing import Any, Dict, Optional

from ...schemas.story_engine import StoryEnginePayloadV3


def _dump(obj: Any) -> Any:
    if obj is None:
        return None
    if hasattr(obj, "model_dump"):
        try:
            return obj.model_dump(exclude_none=True)
        except TypeError:
            return obj.model_dump()  # type: ignore[attr-defined]
    if isinstance(obj, (dict, list)):
        return deepcopy(obj)
    return obj


def _build_diff_section(
    current: Optional[StoryEnginePayloadV3],
    previous: Optional[StoryEnginePayloadV3],
) -> Optional[Dict[str, Any]]:
    if previous is None or current is None:
        return None

    try:
        from .payload_diff import diff_payload_v3  # type: ignore
    except Exception:  # pragma: no cover - optional dependency
        diff_payload_v3 = None

    current_dump = _dump(current)
    previous_dump = _dump(previous)

    if diff_payload_v3:
        try:
            return diff_payload_v3(previous, current)  # type: ignore[misc]
        except Exception:  # pragma: no cover - fallback below
            pass

    return {"previous": previous_dump, "current": current_dump}


def build_debug_snapshot(
    payload_v3: StoryEnginePayloadV3,
    orchestrator_trace: Any,
    eval_context: Any,
    worldbook_context: Any,
    previous_payload_v3: Optional[StoryEnginePayloadV3] = None,
) -> Dict[str, Any]:
    meta_dump = _dump(getattr(payload_v3, "meta", None)) or {}
    generation_settings_dump = _dump(getattr(payload_v3, "generation_settings", None)) or {}

    metadata = {
        "scene_id": meta_dump.get("scene_id"),
        "chapter_id": meta_dump.get("chapter_id"),
        "project_id": meta_dump.get("project_id"),
        "novel_id": meta_dump.get("novel_id"),
        "model": generation_settings_dump.get("model"),
        "timestamp": datetime.utcnow().isoformat() + "Z",
    }
    metadata = {key: value for key, value in metadata.items() if value is not None}

    contexts = {
        "merged": _dump(getattr(payload_v3, "merged_context", None)),
        "template": _dump(getattr(payload_v3, "template_context", None)),
        "pattern": [_dump(p) for p in getattr(payload_v3, "pattern_feature_context", [])],
        "orchestrator": _dump(getattr(payload_v3, "orchestrator_context", None)),
        "worldbook": _dump(worldbook_context) or _dump(getattr(payload_v3, "worldbook_context", None)),
        "evaluator": _dump(eval_context) or _dump(getattr(payload_v3, "evaluator_context", None)),
    }

    return {
        "metadata": metadata,
        "contexts": contexts,
        "trace": deepcopy(orchestrator_trace),
        "diff": _build_diff_section(current=payload_v3, previous=previous_payload_v3),
    }
