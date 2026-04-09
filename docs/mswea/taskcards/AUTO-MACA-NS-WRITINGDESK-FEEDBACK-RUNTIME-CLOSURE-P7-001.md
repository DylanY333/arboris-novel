task_id: AUTO-MACA-NS-WRITINGDESK-FEEDBACK-RUNTIME-CLOSURE-P7-001
title: Prove WritingDesk feedback runtime closure from canonical snapshot
owner_role: builder
priority: P1
state: READY
MODULE_ID=M12
RECOVERY_CLASS=impl_ready
VERIFY_CMD_ONE=pytest backend/tests/writingdesk/test_evaluator_writingdesk_feedback_proof_v1.py
EXECUTION_TARGET=mac_a_product
RUNNER_TRANSPORT=ssh
WORKDIR_ROOT_EXPECTED=/Users/dylanyeh/Dev/Projects/arboris-novel-v1.1.0-enhanced
ROUTING_LABEL=TARGET:MACA_PRODUCT
ROUTE_SIGNATURE=mac_a_product|ssh|/Users/dylanyeh/Dev/Projects/arboris-novel-v1.1.0-enhanced
OPENCLAW_NODE_ALIAS=Lisa
OPENCLAW_NODE_ROLE=mac_a_openclaw

depends_on: []
required_skills: novel-system-autoflow
forbidden_skills: novel-autoloop-ops

goal: Prove that evaluator-derived snapshot feedback closes into the WritingDesk revision surface through one canonical, non-bypass runtime path.
scope_in: MACA_HOST=mac_a_gitstation MACA_WORKDIR=/Users/dylanyeh/Dev/Projects/arboris-novel-v1.1.0-enhanced TASK_PHASE=impl TASK_CLUSTER=writingdesk_feedback_runtime_closure
scope_out: no control-plane changes; no new skill work; no OpenMemory; no DBQA deepening; no novel_decomp; no ChapterEvaluation schema changes; no DB/API fallback; no snapshot+persistence merge; no next-gen loop enablement

PRIMARY_SINK=revision_checklist
SECONDARY_SINKS=revision_prompt,publish_revision_bundle
ONLY_SOURCE=payload_v3.evaluator_context
FORBIDDEN_SOURCE=DB,ChapterEvaluation,UI_mock
VERIFY_CMD=pytest backend/tests/writingdesk/test_evaluator_writingdesk_feedback_proof_v1.py
NEXT_GEN_SEED_POLICY=present_but_disabled
NS-FEEDBACK-CANONICAL-SURFACE-001=snapshot_only

acceptance:
- MACA_CMD=pytest backend/tests/writingdesk/test_evaluator_writingdesk_feedback_proof_v1.py
- MACA_CMD=pytest backend/tests/writingdesk/test_consume_snapshot_v1.py backend/tests/writingdesk/test_consume_snapshot_api_v1.py backend/tests/writingdesk/test_snapshot_viewmodel_v1.py
- MACA_CMD=npm test -- frontend/tests/writingdesk/test_snapshot_consume.spec.ts
MACA_CMD=pytest backend/tests/writingdesk/test_evaluator_writingdesk_feedback_proof_v1.py
MACA_CMD=pytest backend/tests/writingdesk/test_consume_snapshot_v1.py backend/tests/writingdesk/test_consume_snapshot_api_v1.py backend/tests/writingdesk/test_snapshot_viewmodel_v1.py
MACA_CMD=npm test -- frontend/tests/writingdesk/test_snapshot_consume.spec.ts

dod:
- primary closure is proven at revision_checklist
- secondary sinks are same-source with the primary sink
- proof excludes DB, ChapterEvaluation, and UI mock as sources
- missing canonical feedback or id mismatch is fail-closed
- next_gen_seed remains present but disabled and unconsumed
- verification artifacts generated
- plane evidence comment posted

test_gate:
- lint_required: false
- smoke_required: true
- contract_required: true
- pytest_required_if_present: true

final_outputs:
- FINAL_OUTPUT_PATH=/Users/dylanyeh/Dev/Projects/arboris-novel-v1.1.0-enhanced/docs/arch/novel_system_evaluator_writingdesk_feedback_proof_v1.md
- FINAL_REVIEW_ARTIFACT=/Users/dylanyeh/Dev/Projects/arboris-novel-v1.1.0-enhanced/docs/ssot/novel_system_evaluator_writingdesk_feedback_contract_v1.json
- DURABLE_OUTPUT_ROOT=/Users/dylanyeh/plane_import/audit/v3
- DURABLE_OUTPUT_ROOT=/Users/dylanyeh/Dev/Projects/arboris-novel-v1.1.0-enhanced/artifacts

dep_evidence:
- /Users/dylanyeh/Dev/Projects/arboris-novel-v1.1.0-enhanced/docs/arch/novel_system_progress_blueprint_brief_v1.md
- /Users/dylanyeh/Dev/Projects/arboris-novel-v1.1.0-enhanced/docs/taskmaps/novel_system_taskmap_brief_v1.md

evidence:
- evidence_id: EVID-AUTO-MACA-NS-WRITINGDESK-FEEDBACK-RUNTIME-CLOSURE-P7-001-<UTC>
- artifact_path: /Users/dylanyeh/plane_import/audit/v3/AUTO-MACA-NS-WRITINGDESK-FEEDBACK-RUNTIME-CLOSURE-P7-001/AUTO-MACA-NS-WRITINGDESK-FEEDBACK-RUNTIME-CLOSURE-P7-001_proof.md
- artifact_path: /Users/dylanyeh/plane_import/audit/v3/AUTO-MACA-NS-WRITINGDESK-FEEDBACK-RUNTIME-CLOSURE-P7-001/AUTO-MACA-NS-WRITINGDESK-FEEDBACK-RUNTIME-CLOSURE-P7-001_run.json
- artifact_path: /Users/dylanyeh/plane_import/audit/v3/AUTO-MACA-NS-WRITINGDESK-FEEDBACK-RUNTIME-CLOSURE-P7-001/AUTO-MACA-NS-WRITINGDESK-FEEDBACK-RUNTIME-CLOSURE-P7-001_command.log
- verify_command: pytest backend/tests/writingdesk/test_evaluator_writingdesk_feedback_proof_v1.py
- expected_marker: RESULT=PASS
- plane_comment_permalink: <pending>

commit: <pending>
tag: AUTO-MACA-NS-WRITINGDESK-FEEDBACK-RUNTIME-CLOSURE-P7-001-evidence-<UTC>

rollback:
- no next-gen runtime path may be enabled in this task
- revert to canonical snapshot consume-only behavior if new feedback closure proof fails

notes:
- P7 closure target is WritingDesk revision surface, not next-generation loop.
- `revision_checklist` is the primary sink and sole closure judge.
- `revision_prompt` and `publish_revision_bundle` are secondary and must remain same-source.
- P8 seed may be present only as disabled schema-ready fields:
  - `next_gen_seed.enabled=false`
  - `next_gen_seed.source=evaluation_preview`
  - `next_gen_seed.revision_ref=null`
  - `next_gen_seed.intent=null`
  - `next_gen_seed.seed_payload_ref=null`
- Revision surface may carry trace-only metadata:
  - `revision_meta.snapshot_id`
  - `revision_meta.evaluation_hash`
  - `revision_meta.next_gen_candidate=false`
- proof must include:
  - `NEXT_GEN_SEED_PRESENT=true`
  - `NEXT_GEN_SEED_ENABLED=false`
  - `NEXT_GEN_SEED_CONSUMED=false`
