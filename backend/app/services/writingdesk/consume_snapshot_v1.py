from __future__ import annotations

from typing import Any, Dict, Mapping


def read_snapshot_v1(*, snapshot: Mapping[str, Any]) -> Dict[str, Any]:
    """
    WritingDesk consume-only snapshot reader (v1).

    - Deterministic: same input -> same output.
    - Read-only: MUST NOT mutate input mapping.
    - MUST NOT invoke PromptEngine / Evaluator.
    """
    def _flatten_canonical(envelope: Mapping[str, Any]) -> Dict[str, Any]:
        rendered = envelope.get("rendered")
        if not isinstance(rendered, Mapping):
            return {}
        return {
            "snapshot_id": envelope.get("snapshot_id"),
            "snapshot_sha256": envelope.get("snapshot_sha256"),
            "generation_result": rendered.get("generation_result"),
            "evaluation_preview": rendered.get("evaluation_preview"),
        }

    candidate: Mapping[str, Any]
    payload_v3: Mapping[str, Any] = {}
    meta: Mapping[str, Any] = {}
    next_gen_seed: Mapping[str, Any] = {}
    if "rendered" in snapshot:
        candidate = _flatten_canonical(snapshot)
        raw_payload_v3 = snapshot.get("payload_v3")
        raw_meta = snapshot.get("meta")
        raw_next_gen_seed = snapshot.get("next_gen_seed")
        payload_v3 = raw_payload_v3 if isinstance(raw_payload_v3, Mapping) else {}
        meta = raw_meta if isinstance(raw_meta, Mapping) else {}
        next_gen_seed = raw_next_gen_seed if isinstance(raw_next_gen_seed, Mapping) else {}
    else:
        candidate = snapshot

    required = ["snapshot_id", "snapshot_sha256", "generation_result", "evaluation_preview"]
    missing = [k for k in required if k not in candidate or candidate.get(k) is None]
    if missing:
        return {"ok": False, "error": "missing_fields", "missing": missing}

    evaluation_source = meta.get("evaluation_source")
    if meta and evaluation_source != "payload_v3.evaluator_context":
        return {"ok": False, "error": "invalid_evaluation_source"}

    evaluator_context = payload_v3.get("evaluator_context")
    if payload_v3 and evaluator_context is not None and candidate["evaluation_preview"] != evaluator_context:
        return {"ok": False, "error": "evaluation_source_mismatch"}

    if next_gen_seed and bool(next_gen_seed.get("enabled")):
        return {"ok": False, "error": "next_gen_disabled_in_p7"}

    # Return a stable dict with stable key order (python preserves insertion order)
    return {
        "ok": True,
        "snapshot_id": candidate["snapshot_id"],
        "snapshot_sha256": candidate["snapshot_sha256"],
        "generation_result": candidate["generation_result"],
        "evaluation_preview": candidate["evaluation_preview"],
    }
