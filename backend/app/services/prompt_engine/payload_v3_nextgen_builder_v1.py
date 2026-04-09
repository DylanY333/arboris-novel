from __future__ import annotations

from copy import deepcopy
from typing import Any, Dict, Mapping

from app.schemas.story_engine import StoryEnginePayloadV3


def dump_payload_v3_with_extras(*, payload_v3: StoryEnginePayloadV3) -> Dict[str, Any]:
    payload = payload_v3.model_dump(exclude_none=False)
    extra = getattr(payload_v3, "model_extra", None)
    if isinstance(extra, Mapping):
        payload.update(deepcopy(dict(extra)))
    return payload


def build_payload_v3_next(*, payload_v3: StoryEnginePayloadV3, revision_context: Mapping[str, Any]) -> StoryEnginePayloadV3:
    if not isinstance(revision_context, Mapping) or not revision_context:
        raise RuntimeError("revision_context_required")

    payload = dump_payload_v3_with_extras(payload_v3=payload_v3)
    payload["revision_context"] = deepcopy(dict(revision_context))
    payload["generation_mode"] = "revision_driven"
    return StoryEnginePayloadV3.model_validate(payload)
