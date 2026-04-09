# NS Corrective Story Rollout v1

## Purpose
- Continue from the green `NS Combined Corrective Wave v2` pilot without reopening `v5`.
- Promote the approved chapters 1-3 pilot outputs into a full-book corrective rollout lane.
- Keep release and cutover out of scope because the 48h stability gate is still `FAIL`.

## Current Truth
- `QA-NS-CORRECTIVE-PILOT-001-IMPL-v1` passed with:
  - `meta_leak_count = 0`
  - `route_beat_realization_score = 1.0`
  - `voice_separation_score = 1.0`
  - `reader_pull_score = 0.9333`
- `v5` remains the incident baseline and must stay immutable.
- The pilot chapters 1-3 are now the approved rollout seed and must also stay immutable.
- `stability_window_report_v1.json` still reports:
  - `result = FAIL`
  - `cutover_gate = FAIL`

## Hard Execution Order
1. `SPEC-NS-CORRECTIVE-STORY-002`
2. `SPEC-NS-ROLLOUT-QA-001`
3. `IMPL-NS-STORY-ROLLOUT-002`
4. `IMPL-NS-NARRATIVEUX-004`
5. `QA-NS-CORRECTIVE-ROLLOUT-001`

## Governing Rules
- Single execution lane only.
- Execute only through `/Users/dylanyeh/mswea_runner_surface/plane_tools/auto_exec_entrypoint_v1.sh`.
- All product mutation and validation happen on macA canonical repo or approved macA worktree only.
- `v5` canonical outputs must not be overwritten.
- Pilot outputs from `artifacts/e2e_longform_mission_v5_corrective_pilot_v1/` must not be overwritten.
- Chapters 1-3 for rollout are consumed from approved pilot artifacts, not regenerated in place.
- Story rollout is not a release or cutover card.

## Full-Book Rollout Scope
- In-scope:
  - rewrite chapters 4-15 into scene-based fiction
  - compose a 15-chapter corrective rollout artifact using locked pilot chapters 1-3 plus rewritten chapters 4-15
  - preserve:
    - `engine_id = ENG-EXPLOSIVE-INVESTIGATION`
    - `selected_branch_id = branch-2`
    - approved voice registry
    - normalized authority and narrative UX contracts
  - emit rollout review and board artifacts
- Out-of-scope:
  - any overwrite of `v5`
  - any overwrite of pilot chapter files
  - provider behavior redesign
  - release or cutover promotion

## Deliverable Roots
- Rollout story artifacts:
  - `/Users/dylanyeh/Dev/Projects/arboris-novel-v1.1.0-enhanced/artifacts/e2e_longform_mission_v5_corrective_rollout_v1/`
- Rollout Narrative UX artifacts:
  - `/Users/dylanyeh/Dev/Projects/arboris-novel-v1.1.0-enhanced/artifacts/qa/narrative_ux_corrective_rollout_v1/`
- Rollout board artifacts:
  - `/Users/dylanyeh/plane_import/audit/v3/fullchain_validation_board_corrective_rollout_v1.{json,md}`

## Gates
- `LOCK-001`: non-macA or non-whitelisted worktree execution fails closed.
- `LOCK-002`: durable retention missing fails closed.
- `LOCK-003`: overwrite of any `v5` canonical story artifact fails closed.
- `LOCK-004`: overwrite of any pilot output under `artifacts/e2e_longform_mission_v5_corrective_pilot_v1/` fails closed.
- `LOCK-005`: rollout must consume the approved pilot chapter hashes for chapters 1-3.

## Exit Criteria
- Full-book rollout artifacts exist and are durable.
- Chapters 1-3 remain byte-identical to approved pilot outputs.
- Chapters 4-15 contain zero middle-layer leak phrases.
- 15-chapter route beat chain is eventized, not summarized.
- Cross-surface IDs remain aligned after rollout.
- Board uses reason codes only and does not claim cutover readiness while stability is still `FAIL`.
