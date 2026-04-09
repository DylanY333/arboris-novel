# Novel System Evaluator -> WritingDesk Feedback Proof v1

## Verdict
- Status: `proven`
- Finding: `snapshot_revision_surface_runtime_closure`
- Rule: `no runtime evidence = does not exist`

## Feedback Contract
- Source: `payload_v3.evaluator_context`
- Only source: `payload_v3.evaluator_context`
- Transport: `snapshot surface first`
- Sink: `WritingDesk revision surface`
- Primary sink: `revision_checklist`
- Secondary sinks:
  - `revision_prompt`
  - `publish_revision_bundle`
- Canonical surface: `snapshot`
- Required snapshot fields:
  - `task_id`
  - `snapshot_id`
  - `snapshot_sha256`
  - `payload_v3`
  - `rendered.generation_result`
  - `rendered.evaluation_preview`
  - `meta.evaluation_source`
  - `meta.evaluation_hash`
  - `meta.snapshot_created_at`
- Required revision surface fields:
  - `revision.checklist`
  - `revision.prompt`
  - `revision.publish_revision_bundle`
  - `revision.meta.snapshot_id`
  - `revision.meta.evaluation_hash`
  - `revision.meta.next_gen_candidate`
- Secondary persistence surface: `ChapterEvaluation`
- Forbidden:
  - direct DB/API evaluation reads
  - snapshot+persistence merge
  - UI-generated snapshot ids or hashes
  - DB / `ChapterEvaluation` / UI mock as evaluator sources

## Runtime Proof
1. Function proof
   - Type: `function`
   - Location: `/Users/dylanyeh/Dev/Projects/arboris-novel-v1.1.0-enhanced/backend/app/services/prompt_engine/e2e_full_loop_v1.py`
   - Invocation: `run_full_loop(payload_v3=...)`
   - Evidence ref: `backend/tests/writingdesk/test_evaluator_writingdesk_feedback_proof_v1.py::test_prompt_engine_snapshot_is_the_canonical_writingdesk_feedback_surface`
   - Result:
     - prompt-engine full loop fails closed when `payload_v3.evaluator_context` is absent
     - the returned snapshot includes `snapshot_id`, `snapshot_sha256`, `rendered.generation_result`, and `rendered.evaluation_preview`
     - `rendered.evaluation_preview` is byte-stable with `payload_v3.evaluator_context`
     - `meta.evaluation_source = payload_v3.evaluator_context`
     - `meta.evaluation_hash = sha256(stable_json(rendered.evaluation_preview))`

2. Function proof
   - Type: `function`
   - Location: `/Users/dylanyeh/Dev/Projects/arboris-novel-v1.1.0-enhanced/backend/app/services/prompt_engine/snapshot_index_writer_v1.py`
   - Invocation: `record_snapshot(snapshot_body=..., producer_task_id=...)`
   - Evidence ref: `backend/tests/prompt_engine/test_snapshot_index_writer_v1.py`
   - Result:
     - writer is the only source of `snapshot_id`, `snapshot_sha256`, and `meta.snapshot_created_at`
     - persisted file, index entry, and returned metadata agree on canonical snapshot identity
     - `sha256` remains a backward-compat mirror of `snapshot_sha256`

3. Function proof
   - Type: `function`
   - Location: `/Users/dylanyeh/Dev/Projects/arboris-novel-v1.1.0-enhanced/backend/app/services/writingdesk/consume_snapshot_v1.py`
   - Invocation: `read_snapshot_v1(snapshot=...)`
   - Evidence ref:
     - `backend/tests/writingdesk/test_consume_snapshot_v1.py`
     - `backend/tests/writingdesk/test_consume_snapshot_api_v1.py`
     - `backend/tests/writingdesk/test_snapshot_viewmodel_v1.py`
   - Result:
     - WritingDesk consume path accepts canonical nested snapshot input
     - consume/viewmodel layer deterministically flattens to `snapshot_id`, `snapshot_sha256`, `generation_result`, `evaluation_preview`
     - missing canonical fields fail closed instead of falling back to DB or persistence
     - source drift between `payload_v3.evaluator_context` and `rendered.evaluation_preview` fails closed
     - `next_gen_seed.enabled=true` fails closed in P7

4. Function proof
   - Type: `function`
   - Location: `/Users/dylanyeh/Dev/Projects/arboris-novel-v1.1.0-enhanced/backend/app/services/writingdesk/snapshot_viewmodel_v1.py`
   - Invocation: `build_snapshot_viewmodel(snapshot=...)`
   - Evidence ref: `backend/tests/writingdesk/test_evaluator_writingdesk_feedback_proof_v1.py::test_prompt_engine_snapshot_is_the_canonical_writingdesk_feedback_surface`
   - Result:
     - `revision_checklist` is the primary sink and is built from the same canonical `evaluation_preview`
     - `revision_prompt` and `publish_revision_bundle` stay source-consistent with the primary sink
     - `revision_meta.snapshot_id` and `revision_meta.evaluation_hash` preserve source traceability
     - `next_gen_seed` is present but remains disabled and unconsumed in P7

5. Function proof
   - Type: `function`
   - Location: `/Users/dylanyeh/Dev/Projects/arboris-novel-v1.1.0-enhanced/backend/app/services/novel_service.py`
   - Invocation: `add_chapter_evaluation(...)` then `list_recent_evaluations(...)`
   - Evidence ref: `backend/tests/writingdesk/test_evaluator_writingdesk_feedback_proof_v1.py::test_chapter_evaluation_persistence_is_a_secondary_surface`
   - Result:
     - persisted `ChapterEvaluation` records contain `feedback` and `decision`
     - persisted rows do not expose `snapshot_id`, `snapshot_sha256`, `generation_result`, or `evaluation_preview`

## Proven Facts
- PromptEngine full loop now emits a canonical snapshot envelope whose evaluator feedback surface is `payload_v3.evaluator_context -> rendered.evaluation_preview`.
- Snapshot identity comes from the writer, not from UI, DB, or `task_id:hashprefix` synthesis.
- WritingDesk consume path reads the canonical nested snapshot and deterministically flattens it at the boundary.
- WritingDesk revision surface now closes on a single source:
  - `revision_checklist` is the primary sink
  - `revision_prompt` and `publish_revision_bundle` are secondary sinks derived from the same canonical snapshot
- `ChapterEvaluation` persistence remains a separate secondary mirror and cannot by itself satisfy feedback closure.

## Closed Link
- There is now one proven single runtime surface showing that one evaluator result is:
  - emitted as `payload_v3.evaluator_context`
  - carried into `rendered.evaluation_preview`
  - consumed by WritingDesk through the canonical snapshot contract
  - materialized into `revision_checklist`
  - reused by `revision_prompt`
  - reused by `publish_revision_bundle`

## Stop Rule Outcome
- Do not treat `ChapterEvaluation` persistence as WritingDesk closure proof.
- Do not allow UI or DB to synthesize `snapshot_id` or `snapshot_sha256`.
- If `payload_v3.evaluator_context` is absent, stop with `producer_missing_evaluation_surface`.
- If a loaded snapshot's `snapshot_id` mismatches the selected index id, fail closed with `snapshot_identity_mismatch`.
- If `revision_checklist` cannot be proven from the canonical snapshot, P7 fails even if secondary sinks appear populated.

## P8 Seed
- `NEXT_GEN_SEED_PRESENT=true`
- `NEXT_GEN_SEED_ENABLED=false`
- `NEXT_GEN_SEED_CONSUMED=false`

## Verify Command
- `pytest backend/tests/writingdesk/test_evaluator_writingdesk_feedback_proof_v1.py`

## Next Corrective Target
- P7 is now closed on the revision surface. Any follow-up must start from the disabled `next_gen_seed` boundary and must not re-introduce DB/API fallback under `NS-FEEDBACK-CANONICAL-SURFACE-001`.
