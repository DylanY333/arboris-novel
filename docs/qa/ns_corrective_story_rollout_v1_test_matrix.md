# NS Corrective Story Rollout v1 Test Matrix

- `AT-ROLLOUT-001`: rollout outputs land only under `artifacts/e2e_longform_mission_v5_corrective_rollout_v1/`.
- `AT-ROLLOUT-002`: `v5` canonical story artifacts SHA256 remain unchanged.
- `AT-ROLLOUT-003`: pilot chapter files SHA256 remain unchanged.
- `AT-ROLLOUT-004`: rollout story artifact includes `engine_id`, `engine_version`, `selected_branch_id`, `voice_registry_version`, authority statuses, durable retention status.
- `CQ-ROLLOUT-001`: chapters 4-15 have `meta_leak_count == 0`.
- `CQ-ROLLOUT-002`: 15-chapter opening skeleton similarity stays below rollout threshold.
- `CQ-ROLLOUT-003`: 15-chapter ending pattern similarity stays below rollout threshold.
- `CQ-ROLLOUT-004`: each chapter has at least one dialogue exchange, one action turn, and one explicit cost/info drop.
- `CQ-ROLLOUT-005`: route beat chain is realized by function across all 15 chapters.
- `CHAR-ROLLOUT-001`: 沈潮生 / 阮霧燈 / 顧環擇 comply with `decision_order`, `conflict_response_order`, and `forbidden_decision_patterns`.
- `UX-ROLLOUT-001`: rollout Narrative UX packet aligns IDs across dashboard, WritingDesk, Lisa, API, DB, review packet, and board.
- `LOCK-ROLLOUT-001`: non-macA execution fails closed.
- `LOCK-ROLLOUT-002`: durable retention missing fails closed.
- `LOCK-ROLLOUT-003`: overwrite of `v5` or pilot artifacts fails closed.
- `BOARD-ROLLOUT-001`: rollout board emits reason codes only.
- `BOARD-ROLLOUT-002`: if stability remains `FAIL`, board must emit `RH-STAB-001` and keep `cutover_status=HOLD`.
