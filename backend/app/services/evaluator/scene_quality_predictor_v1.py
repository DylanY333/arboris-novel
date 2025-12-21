from __future__ import annotations

from typing import Any, Dict, Mapping, Optional


def _clamp01(x: float) -> float:
    if x < 0.0:
        return 0.0
    if x > 1.0:
        return 1.0
    return x


def _mean01(scores: Any) -> float:
    """
    Deterministic mean in [0,1] from a list-like of floats/ints.
    Missing/invalid -> 0.0 (degrade-safe).
    """
    if scores is None:
        return 0.0
    if isinstance(scores, (str, bytes)):
        return 0.0
    vals = []
    try:
        for v in scores:
            if isinstance(v, (int, float)):
                vals.append(float(v))
    except TypeError:
        return 0.0
    if not vals:
        return 0.0
    # normalize if looks like 0..100
    mx = max(vals)
    if mx > 1.0:
        vals = [v / 100.0 for v in vals]
    return _clamp01(sum(vals) / float(len(vals)))


def _parse_weights_from_ssot(path: str) -> Dict[str, float]:
    """
    Parse key: number lines from weights SSOT (repo-local).
    Fails closed: missing keys default to 0.0.
    """
    out: Dict[str, float] = {}
    try:
        with open(path, "r", encoding="utf-8") as f:
            for line in f:
                s = line.strip()
                if not s or s.startswith("#"):
                    continue
                if ":" not in s:
                    continue
                k, v = s.split(":", 1)
                k = k.strip()
                v = v.strip()
                try:
                    out[k] = float(v)
                except ValueError:
                    continue
    except FileNotFoundError:
        return out
    return out


def predict_scene_quality_v1(
    *,
    evaluator_context: Optional[Mapping[str, Any]],
    pattern_fit_score: Optional[float],
) -> Dict[str, Any]:
    """
    Scene Quality Predictor v1 (rule-based, deterministic, consume-only).

    Inputs:
      - evaluator_context.scene_scores (list[float] or list[int], 0..1 or 0..100)
      - pattern_fit_score (float, 0..1 or 0..100)

    Output (dict-only):
      - quality_score: float in [0,1]
      - rationale: str (deterministic)
      - weights: dict[str,float] (echo only)

    NOTE: weights are loaded from repo-local SSOT:
      openspec/specs/eval/scene_quality_predictor_weights_v1.md
    """
    weights_path = "openspec/specs/eval/scene_quality_predictor_weights_v1.md"
    w = _parse_weights_from_ssot(weights_path)

    scene_w = float(w.get("scene_component_weight", 0.0))
    pattern_w = float(w.get("pattern_component_weight", 0.0))
    rag_w = float(w.get("rag_component_weight", 0.0))

    scene_scores = None
    if evaluator_context and isinstance(evaluator_context, Mapping):
        scene_scores = evaluator_context.get("scene_scores")

    scene_mean = _mean01(scene_scores)

    pf = 0.0
    if isinstance(pattern_fit_score, (int, float)):
        pf = float(pattern_fit_score)
        if pf > 1.0:
            pf = pf / 100.0
    pf = _clamp01(pf)

    # SSOT algorithm: clamp01(scene_w*mean01(scene_scores)+pattern_w*clamp01(pf)+rag_w*0.0)
    raw = (scene_w * scene_mean) + (pattern_w * pf) + (rag_w * 0.0)
    quality = _clamp01(raw)

    rationale = (
        f"scene_mean={scene_mean:.4f}; pattern_fit={pf:.4f}; "
        f"w_scene={scene_w:.4f}; w_pattern={pattern_w:.4f}; w_rag={rag_w:.4f}"
    )
    return {
        "quality_score": quality,
        "rationale": rationale,
        "weights": {
            "scene_component_weight": scene_w,
            "pattern_component_weight": pattern_w,
            "rag_component_weight": rag_w,
        },
    }


__all__ = ["predict_scene_quality_v1"]
