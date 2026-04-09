# NS Combined Corrective Wave v2

## Execution Order
1. `SPEC-NS-CORRECTIVE-STORY-001`
2. `SPEC-NS-ENGINELAB-001`
3. `SPEC-NS-VOICE-001`
4. `SPEC-NS-EVAL-001`
5. `IMPL-NS-SCHEMA-NORMALIZE-001`
6. `QA-NS-CONTRACT-RECERT-001`
7. `IMPL-NS-STORY-CORRECTIVE-001`
8. `IMPL-NS-NARRATIVEUX-003`
9. `QA-NS-CORRECTIVE-PILOT-001`

## Governing Rules
- normalize contracts first
- no overwrite of `v5` canonical outputs
- `LOCK-003` is fail-closed
- board consumes reason codes only

## Pilot Success
- `meta_leak_count == 0`
- `route_beat_realization_score == 1.0`
- `voice_separation_score(ch1..3) >= 0.70`
- `reader_pull_score(ch1..3) >= 0.70`
