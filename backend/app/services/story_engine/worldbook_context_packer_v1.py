from __future__ import annotations

from typing import Any, Dict, Mapping, Optional, Sequence

from app.services.evaluator.worldbook_context_engine_v1 import (
    build_worldbook_context_pack_v1,
    evaluate_worldbook_context_pack_v1,
)


def run_worldbook_context_engine_v1(
    scene_text: str,
    candidates: Sequence[Mapping[str, Any]],
    context: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]:
    baseline_pack = _baseline_pack(candidates, context)
    evaluation_before = evaluate_worldbook_context_pack_v1(scene_text, baseline_pack, context)
    pack = build_worldbook_context_pack_v1(scene_text, candidates, context)
    evaluation_after = evaluate_worldbook_context_pack_v1(scene_text, pack["selected_candidates"], context)
    relevance_improved = _relevance_improved(evaluation_before, evaluation_after)
    bounded_pack = len(pack["selected_candidates"]) <= int(pack["pack_limit"])
    regression = _story_quality_regression_detected(evaluation_before, evaluation_after)
    return {
        "scene_text": scene_text,
        "evaluation_before": evaluation_before,
        "context_pack": pack,
        "evaluation_after": evaluation_after,
        "bounded_pack_assembly_pass": bounded_pack,
        "relevance_improvement_observable": relevance_improved,
        "story_quality_regression_detected": regression,
        "prior_phase_regression_detected": regression,
    }


def _baseline_pack(
    candidates: Sequence[Mapping[str, Any]],
    context: Optional[Mapping[str, Any]],
) -> Sequence[Mapping[str, Any]]:
    limit = int((context or {}).get("max_context_items", 3) or 3)
    return list(candidates)[: max(1, min(limit, 5))]


def _relevance_improved(before: Mapping[str, Any], after: Mapping[str, Any]) -> bool:
    if len(after.get("issues", [])) < len(before.get("issues", [])):
        return True
    before_total = float(before.get("relevance_score", 0.0) or 0.0) + float(before.get("precision_score", 0.0) or 0.0)
    after_total = float(after.get("relevance_score", 0.0) or 0.0) + float(after.get("precision_score", 0.0) or 0.0)
    return after_total > before_total


def _story_quality_regression_detected(before: Mapping[str, Any], after: Mapping[str, Any]) -> bool:
    if len(after.get("issues", [])) > len(before.get("issues", [])):
        return True
    if float(after.get("relevance_score", 0.0) or 0.0) + 0.01 < float(before.get("relevance_score", 0.0) or 0.0):
        return True
    if float(after.get("precision_score", 0.0) or 0.0) + 0.01 < float(before.get("precision_score", 0.0) or 0.0):
        return True
    return False


__all__ = ["run_worldbook_context_engine_v1"]
