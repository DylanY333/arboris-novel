# SPEC-NS-CORRECTIVE-STORY-002

## Goal
- Roll the approved corrective pilot forward into a full 15-chapter corrective story artifact.
- Preserve the pilot as locked truth for chapters 1-3.
- Rewrite chapters 4-15 only, then compose the full-book corrective rollout artifact.

## Inputs
- Locked baseline:
  - `/Users/dylanyeh/Dev/Projects/arboris-novel-v1.1.0-enhanced/artifacts/e2e_longform_mission_v5/story/short_story_output_v5.md`
- Locked pilot inputs:
  - `/Users/dylanyeh/Dev/Projects/arboris-novel-v1.1.0-enhanced/artifacts/e2e_longform_mission_v5_corrective_pilot_v1/chapter_1_rewrite_scene_based_v1.md`
  - `/Users/dylanyeh/Dev/Projects/arboris-novel-v1.1.0-enhanced/artifacts/e2e_longform_mission_v5_corrective_pilot_v1/chapter_2_rewrite_scene_based_v1.md`
  - `/Users/dylanyeh/Dev/Projects/arboris-novel-v1.1.0-enhanced/artifacts/e2e_longform_mission_v5_corrective_pilot_v1/chapter_3_rewrite_scene_based_v1.md`
  - `/Users/dylanyeh/Dev/Projects/arboris-novel-v1.1.0-enhanced/artifacts/e2e_longform_mission_v5_corrective_pilot_v1/rewrite_strategy_packet_v1.json`
  - `/Users/dylanyeh/Dev/Projects/arboris-novel-v1.1.0-enhanced/artifacts/e2e_longform_mission_v5_corrective_pilot_v1/corrective_execution_summary_v1.json`
- Planning and truth inputs:
  - `mission_outline_artifact_v5.json`
  - `mission_detail_outline_artifact_v5.json`
  - `mission_selected_route_v5.json`
  - normalized voice registry
  - normalized story artifact
  - normalized truth report

## Hard Constraints
1. Do not overwrite `v5`.
2. Do not overwrite pilot outputs.
3. chapters 1-3 are consumed from approved pilot artifacts and must be copied from the approved pilot outputs, not regenerated.
4. Chapters 4-15 must not contain:
   - `章義務卡`
   - `場景義務卡`
   - `引擎`
   - `壓力規則`
   - `新增的是`
   - `失去的是`
   - `被選中的路線`
5. The rollout must preserve:
   - `ENG-EXPLOSIVE-INVESTIGATION`
   - `branch-2`
   - 沈潮生 / 阮霧燈 / 顧環擇 pressure triangle
   - route functional commitments
6. All outputs must land in durable roots and produce a retention receipt.

## Required Outputs
- `story/short_story_output_v5_corrective_rollout_v1.md`
- `story/mission_story_artifact_v5_corrective_rollout_v1.json`
- `review/mission_publishability_review_v5_corrective_rollout_v1.json`
- `review/mission_artifact_truth_report_v3.json`
- `qa/chapter_repetition_report_rollout_v1.json`
- `qa/meta_leak_report_rollout_v1.json`
- `planning/rollout_execution_summary_v1.json`
- `retention_receipt_v1.json`

## Validation Rules
- Chapters 1-3 hash must match approved pilot chapter hashes.
- Chapters 4-15 must have `meta_leak_count == 0`.
- No chapter may reuse the pilot's opening or ending skeleton as a blind template.
- Route beats must be validated by function, not exact string naming.
- Any failed hash lock, leak gate, or durable retention gate is fail-closed.
