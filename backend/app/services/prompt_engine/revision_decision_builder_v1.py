from __future__ import annotations

import hashlib
import json
from copy import deepcopy
from typing import Any, Dict, Mapping, Optional


def _stable_json(obj: Any) -> str:
    return json.dumps(obj, ensure_ascii=True, sort_keys=True, separators=(",", ":"), default=str)


def _normalize_score(value: Any) -> Optional[float]:
    if isinstance(value, (int, float)):
        return float(value)
    if isinstance(value, str):
        try:
            return float(value)
        except ValueError:
            return None
    return None


def _normalize_list(value: Any) -> list[str]:
    if not isinstance(value, list):
        return []
    return [str(item).strip() for item in value if str(item).strip()]


def _normalized_fields(value: Mapping[str, Any]) -> Dict[str, Any]:
    return {
        "score": _normalize_score(value.get("score")),
        "revision_checklist": _normalize_list(value.get("revision_checklist")),
        "revision_suggestions": _normalize_list(value.get("revision_suggestions")),
        "evaluator_hints": _normalize_list(value.get("evaluator_hints")),
    }


def _read_mapping(snapshot: Mapping[str, Any], key: str) -> Mapping[str, Any]:
    value = snapshot.get(key)
    return value if isinstance(value, Mapping) else {}


def _read_nested_mapping(container: Mapping[str, Any], key: str) -> Mapping[str, Any]:
    value = container.get(key)
    return value if isinstance(value, Mapping) else {}


def _read_hash(source: Mapping[str, Any]) -> Optional[str]:
    value = source.get("evaluation_hash")
    return value if isinstance(value, str) and value.strip() else None


def _validate_snapshot_sources(snapshot: Mapping[str, Any]) -> tuple[Dict[str, Any], str]:
    payload_v3 = _read_nested_mapping(snapshot, "payload_v3")
    rendered = _read_nested_mapping(snapshot, "rendered")
    meta = _read_nested_mapping(snapshot, "meta")

    evaluator_context = _read_nested_mapping(payload_v3, "evaluator_context")
    evaluation_preview = _read_nested_mapping(rendered, "evaluation_preview")

    if not evaluator_context or not evaluation_preview:
        raise RuntimeError("snapshot_source_truth_unproven")

    meta_hash = _read_hash(meta)
    evaluator_hash = _read_hash(evaluator_context)
    preview_hash = _read_hash(evaluation_preview)

    if evaluator_hash and preview_hash and evaluator_hash != preview_hash:
        raise RuntimeError("snapshot_source_truth_unproven")
    if meta_hash and evaluator_hash and meta_hash != evaluator_hash:
        raise RuntimeError("snapshot_source_truth_unproven")
    if meta_hash and preview_hash and meta_hash != preview_hash:
        raise RuntimeError("snapshot_source_truth_unproven")

    normalized_context = _normalized_fields(evaluator_context)
    normalized_preview = _normalized_fields(evaluation_preview)
    if normalized_context != normalized_preview:
        raise RuntimeError("snapshot_source_truth_unproven")

    evaluation_hash = meta_hash or evaluator_hash or preview_hash
    if not evaluation_hash:
        evaluation_hash = hashlib.sha256(_stable_json(normalized_preview).encode("utf-8")).hexdigest()

    return normalized_preview, evaluation_hash


def build_revision_decision_v1(*, snapshot: Mapping[str, Any]) -> Dict[str, Any]:
    snapshot_id = snapshot.get("snapshot_id")
    if not isinstance(snapshot_id, str) or not snapshot_id:
        raise RuntimeError("snapshot_source_truth_unproven")

    normalized_preview, evaluation_hash = _validate_snapshot_sources(snapshot)

    issues = normalized_preview["revision_checklist"] or normalized_preview["revision_suggestions"]
    actions = normalized_preview["evaluator_hints"] or list(issues)
    score = normalized_preview["score"]

    if (score is not None and score < 0.5) or len(issues) >= 5:
        priority = "P0"
    elif issues or actions or (score is not None and score < 0.8):
        priority = "P1"
    else:
        priority = "P2"

    rewrite_blocks = issues or actions
    if priority == "P0":
        next_gen_strategy = "full_regen"
    elif priority == "P1":
        next_gen_strategy = "partial_regen"
    else:
        next_gen_strategy = "rewrite"

    decision_body = {
        "snapshot_id": snapshot_id,
        "evaluation_hash": evaluation_hash,
        "issues": deepcopy(issues),
        "actions": deepcopy(actions),
        "priority": priority,
        "rewrite_blocks": deepcopy(rewrite_blocks),
        "next_gen_strategy": next_gen_strategy,
    }

    digest = hashlib.sha256(
        f"{snapshot_id}|{evaluation_hash}|{_stable_json(decision_body)}".encode("utf-8")
    ).hexdigest()

    return {
        "decision_id": f"revdec:{digest[:16]}",
        **decision_body,
    }
