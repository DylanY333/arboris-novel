## 1. Deferred Implementation Plan (not executed in this proposal-only card)
- [ ] 1.1 Implement `evaluate_story_quality(chapter_text, engine_id, chapter_index)` as a deterministic proxy scorer in `revision_decision_builder_v1.py`.
- [ ] 1.2 Implement `detect_hollow_progress(chapter_text, engine_id, chapter_index)` and `evaluate_commercial_viability(chapter_text, engine_id, chapter_index)` as deterministic textual proxy evaluators.
- [ ] 1.3 Attach future quality outputs additively inside `revision_decision_v1`, `payload_v3_next.revision_context`, `next_generation_result`, and `next_generation_result.payload_v3.revision_context` without adding a new top-level loop key.
- [ ] 1.4 Implement `build_quality_constraint_block(engine_id, chapter_index)` as a weak revision-driven prompt add-on inside the existing prompt injection lane.
- [ ] 1.5 Integrate `P9-A2` as the second gate after `P9-A1` in `revision_to_nextgen_loop_v1.py` using the frozen fail codes.
- [ ] 1.6 Add `backend/tests/p9/test_quality_engine_v1.py` as the future backend proof test.
- [ ] 1.7 Run the planned future implementation closure judge recorded in `design.md`.
- [ ] 1.8 Do not start implementation until this OpenSpec change is reviewed and approved.
