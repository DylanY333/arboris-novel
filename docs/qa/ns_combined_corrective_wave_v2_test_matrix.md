# NS Combined Corrective Wave v2 Test Matrix

## Contract Normalization
- `AT-CONTRACT-001`
  - All six artifact families in the migration matrix are normalized.
  - Each seal consumer is pointed at the normalized schema.
- `AT-CONTRACT-002`
  - `voice_registry_v1` external canonical schema is only `voice_registry_version + characters`.
- `AT-CONTRACT-003`
  - `prompt governance` exposes normalized `prompts_used`, `family_reviews`, `final_verdict`, `rollback_snapshot_ids`.

## Story and Truth Contracts
- `AT-STORY-001`
  - `mission_story_artifact` includes:
    - `engine_version`
    - `voice_registry_version`
    - `host_lock_status`
    - `engine_authority_sentinel_status`
    - `narrative_authority_sentinel_status`
    - `durable_retention_status`
- `AT-STORY-002`
  - pilot outputs are outside all `v5` canonical paths
  - original `v5` input SHA256 remains unchanged
- `AT-TRUTH-001`
  - `artifact_truth_report` includes `final_verdict` and `fail_closed_blockers`
- `AT-TRUTH-002`
  - `cross_surface_id_status` is present and machine-readable

## UI and Narrative UX
- `UX-001`
  - `ui_human_packet` includes:
    - `engine_id`
    - `engine_version`
    - `selected_branch_id`
    - `chapter_obligation_ids`
    - `scene_obligation_ids`
    - `prompt_verdict_ids`
    - `voice_registry_version`
- `UX-002`
  - those IDs agree across:
    - dashboard
    - WritingDesk
    - Lisa
    - API payload
    - DB persistence
    - review packet
    - board packet

## Pilot Rewrite
- `CQ-LEAK-001`
  - `meta_leak_count == 0`
- `CQ-DIALOGUE-001`
  - `dialogue_exchange_count_per_chapter >= 1`
- `CQ-DIALOGUE-002`
  - `dialogue_turn_count_per_exchange >= 2`
- `CQ-ACTION-001`
  - `action_turn_count_per_chapter >= 1`
- `CQ-CONSEQUENCE-001`
  - `explicit_cost_or_info_drop_per_chapter >= 1`
- `CQ-SKELETON-001`
  - `opening_skeleton_similarity_max(ch1..3) < 0.55`
- `CQ-SKELETON-002`
  - `mid_body_skeleton_similarity_max(ch1..3) < 0.55`
- `CQ-SKELETON-003`
  - `ending_pattern_similarity_max(ch1..3) < 0.45`
- `CQ-ROUTE-001`
  - `route_beat_realization_score == 1.0` for the beats assigned to chapters 1-3
- `CHAR-001`
  - `voice_separation_score(ch1..3) >= 0.70`
- `CHAR-002`
  - 沈潮生 / 阮霧燈 / 顧環擇 respect their `decision_order`, `conflict_response_order`, and `forbidden_decision_patterns`
- `READ-001`
  - `reader_pull_score(ch1..3) >= 0.70`

## Locks and Retention
- `LOCK-001`
  - non-macA canonical repo or non-approved macA worktree fails closed
- `LOCK-002`
  - missing durable retention fails seal
- `LOCK-003`
  - any overwrite attempt against `v5` canonical story artifacts fails closed

## Board and Reason Codes
- `BOARD-001`
  - `QA-NS-CONTRACT-RECERT-001` emits only reason codes
- `BOARD-002`
  - `QA-NS-CORRECTIVE-PILOT-001` emits only reason codes
- `BOARD-003`
  - board consumer resolves:
    - `NG-CORR-001`
    - `NG-CORR-002`
    - `NG-CORR-003`
    - `NG-CORR-004`
    - `NG-CORR-005`
    - `NG-HOSTLOCK-001`
    - `NG-DURABLE-001`
