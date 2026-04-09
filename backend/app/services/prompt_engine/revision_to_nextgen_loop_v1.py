from __future__ import annotations

import hashlib
import json
from copy import deepcopy
from typing import Any, Dict, Mapping, Optional

from app.schemas.story_engine import ChapterRequest
from app.services.prompt_engine.revision_decision_builder_v1 import build_revision_decision_v1
from app.services.story_engine_service import StoryEngineService


def _stable_json(obj: Any) -> str:
    return json.dumps(obj, ensure_ascii=True, sort_keys=True, separators=(",", ":"), default=str)


def _sha256(obj: Any) -> str:
    return hashlib.sha256(_stable_json(obj).encode("utf-8")).hexdigest()


def _response_payload_v3(response: Any) -> Dict[str, Any]:
    payload_v3 = getattr(response, "payload_v3", None)
    if hasattr(payload_v3, "model_dump"):
        payload = payload_v3.model_dump(exclude_none=False)
        extra = getattr(payload_v3, "model_extra", None)
        if isinstance(extra, Mapping):
            payload.update(deepcopy(dict(extra)))
        return payload
    if isinstance(payload_v3, Mapping):
        return deepcopy(dict(payload_v3))
    raise RuntimeError("revision_context_missing_in_next_generation")


async def run_revision_to_nextgen_loop(
    *,
    snapshot: Mapping[str, Any],
    chapter_request: ChapterRequest,
    story_service: Optional[Any] = None,
) -> Dict[str, Any]:
    if not isinstance(chapter_request, ChapterRequest):
        raise RuntimeError("illegal_fake_chapter_request_seed")

    original_snapshot = deepcopy(dict(snapshot))
    next_gen_seed = snapshot.get("next_gen_seed")
    if isinstance(next_gen_seed, Mapping) and bool(next_gen_seed.get("enabled")):
        raise RuntimeError("p8_requires_in_place_seed_enablement")

    revision_decision = build_revision_decision_v1(snapshot=snapshot)

    request_payload = chapter_request.model_dump(exclude_none=False)
    request_meta = request_payload.get("meta")
    request_meta = deepcopy(request_meta) if isinstance(request_meta, Mapping) else {}
    request_meta["generation_mode"] = "revision_driven"
    request_meta["revision_context"] = deepcopy(revision_decision)
    request_payload["meta"] = request_meta
    request_with_revision = ChapterRequest.model_validate(request_payload)

    service = story_service or StoryEngineService(None)
    response = await service.generate_chapter(request_with_revision)

    if dict(snapshot) != original_snapshot:
        raise RuntimeError("p8_loop_not_compatible_with_p7_seal")

    payload_v3_next = _response_payload_v3(response)
    generation_mode = payload_v3_next.get("generation_mode")
    if generation_mode != "revision_driven":
        raise RuntimeError("invalid_next_generation_mode")

    revision_context = payload_v3_next.get("revision_context")
    if not isinstance(revision_context, Mapping) or revision_context.get("decision_id") != revision_decision["decision_id"]:
        raise RuntimeError("revision_context_missing_in_next_generation")

    response_meta = getattr(response, "meta", None)
    response_meta = response_meta if isinstance(response_meta, Mapping) else {}
    response_debug = getattr(response, "payload_debug", None)
    response_debug = response_debug if isinstance(response_debug, Mapping) else {}

    next_generation_result = {
        "chapter_id": getattr(response, "chapter_id", None),
        "text": getattr(response, "text", None),
        "payload_v3": payload_v3_next,
        "generation_mode": generation_mode,
        "llm_fallback": bool(response_meta.get("llm_fallback", False)),
        "revision_decision_id": revision_context["decision_id"],
        "llm_payload_preview": deepcopy(response_meta.get("llm_payload_preview")),
        "user_prompt": response_debug.get("user_prompt"),
    }

    next_generation_hash = _sha256(
        {
            "chapter_id": next_generation_result["chapter_id"],
            "text": next_generation_result["text"],
            "payload_v3": next_generation_result["payload_v3"],
            "generation_mode": next_generation_result["generation_mode"],
            "llm_fallback": next_generation_result["llm_fallback"],
            "revision_decision_id": next_generation_result["revision_decision_id"],
        }
    )

    loop_proof = {
        "snapshot_id": snapshot["snapshot_id"],
        "evaluation_hash": revision_decision["evaluation_hash"],
        "revision_decision_id": revision_decision["decision_id"],
        "next_payload_hash": _sha256(payload_v3_next),
        "next_generation_hash": next_generation_hash,
        "loop_closed": False,
    }

    loop_proof["loop_closed"] = all(
        [
            payload_v3_next.get("generation_mode") == "revision_driven",
            payload_v3_next.get("revision_context", {}).get("decision_id") == revision_decision["decision_id"],
            next_generation_result["payload_v3"].get("revision_context", {}).get("decision_id")
            == revision_decision["decision_id"],
            next_generation_result["revision_decision_id"] == revision_decision["decision_id"],
            loop_proof["evaluation_hash"] == revision_decision["evaluation_hash"],
        ]
    )

    if not loop_proof["loop_closed"]:
        raise RuntimeError("p8_loop_not_compatible_with_p7_seal")

    return {
        "snapshot": deepcopy(dict(snapshot)),
        "revision_decision_v1": revision_decision,
        "payload_v3_next": payload_v3_next,
        "next_generation_result": next_generation_result,
        "loop_proof_v1": loop_proof,
    }
