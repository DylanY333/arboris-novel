# Scene Quality Predictor Algorithm SSOT v1

This document freezes the allowed binding between normalized signals and the final scene quality output. It does not define runtime infrastructure or evaluator orchestration.

## INPUT_BINDINGS
- normalized_hook_signal -> hook_score
- normalized_focus_signal -> focus_score
- normalized_pacing_signal -> pacing_score
- normalized_immersiveness_signal -> immersiveness_score
- normalized_confidence_signal -> confidence_score

## OUTPUT_FORMULAS
1. `dimension_stack = [hook_score, focus_score, pacing_score, immersiveness_score]`
2. `quality_score = 100 * (coherence_weight * hook_score + clarity_weight * focus_score + consistency_weight * ((pacing_score + immersiveness_score) / 2))`
3. `confidence = min(confidence_score, min(dimension_stack))`
4. `warnings[] = collect_missing_inputs(dimension_stack)`

## WEIGHT_MAP
- `hook_score` uses `coherence_weight`
- `focus_score` uses `clarity_weight`
- `pacing_score` uses `consistency_weight`
- `immersiveness_score` uses `consistency_weight`

## MISSING_INPUT_POLICY
- If any normalized signal is absent, drop it from `dimension_stack` and log a warning.
- If two or more normalized signals are missing, emit `mode=degraded` and reuse the last known weight pairings without modifying SSOT values.
- If `confidence_score` is missing, fall back to the minimum of the remaining dimension scores.
