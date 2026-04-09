# SPEC-NS-EVAL-001

## M16A Engine Regression
- `engine_activation_score`
- `hook_conversion_score`
- `anti_pattern_violation_count`
- `regression_result`

## M16B Narrative QA
- `meta_leak_count`
- `opening_skeleton_similarity`
- `mid_body_skeleton_similarity`
- `ending_pattern_similarity`
- `route_beat_realization_score`
- `voice_separation_score`
- `reader_pull_score`

## Thresholds
- `meta_leak_count == 0`
- `opening_skeleton_similarity_max(ch1..3) < 0.55`
- `mid_body_skeleton_similarity_max(ch1..3) < 0.55`
- `ending_pattern_similarity_max(ch1..3) < 0.45`
- `route_beat_realization_score == 1.0`
