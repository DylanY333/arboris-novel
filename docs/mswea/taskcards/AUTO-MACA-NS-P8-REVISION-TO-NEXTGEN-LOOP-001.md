task_id: AUTO-MACA-NS-P8-REVISION-TO-NEXTGEN-LOOP-001
title: Define revision-to-next-generation loop runtime chain
owner_role: builder
priority: P1
state: READY
MODULE_ID=M12
RECOVERY_CLASS=impl_ready
VERIFY_CMD_ONE=bash -lc './.venv/bin/python -m pytest --no-cov -q backend/tests/p8/test_revision_to_nextgen_loop_v1.py backend/tests/prompt_engine/test_e2e_full_loop_v1.py backend/tests/writingdesk/test_evaluator_writingdesk_feedback_proof_v1.py'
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

goal: Prove one backend-only revision-to-next-generation loop without mutating the sealed P7 canonical snapshot contract.
scope_in: MACA_HOST=mac_a_gitstation MACA_WORKDIR=/Users/dylanyeh/Dev/Projects/arboris-novel-v1.1.0-enhanced TASK_PHASE=impl TASK_CLUSTER=revision_to_next_generation_loop
scope_out: no frontend work; no router or API changes; no DB schema changes; no snapshot contract mutation; no next_gen_seed enablement; no control-plane changes; no OpenMemory

PRIMARY_OBJECTIVE=revision_to_next_generation_loop_enablement
EXPECTED_OUTPUT=runtime_chain_definition_only

acceptance:
- MACA_CMD=bash -lc './.venv/bin/python -m pytest --no-cov -q backend/tests/p8/test_revision_to_nextgen_loop_v1.py backend/tests/prompt_engine/test_e2e_full_loop_v1.py backend/tests/writingdesk/test_evaluator_writingdesk_feedback_proof_v1.py'
MACA_CMD=bash -lc './.venv/bin/python -m pytest --no-cov -q backend/tests/p8/test_revision_to_nextgen_loop_v1.py backend/tests/prompt_engine/test_e2e_full_loop_v1.py backend/tests/writingdesk/test_evaluator_writingdesk_feedback_proof_v1.py'

dod:
- revision-to-next-generation loop is proven through a separate backend wrapper
- P7 canonical snapshot contract remains unchanged
- next_gen_seed remains disabled on the canonical snapshot path
- verification artifacts generated
- plane evidence comment posted

test_gate:
- lint_required: false
- smoke_required: true
- contract_required: true
- pytest_required_if_present: true

final_outputs:
- FINAL_OUTPUT_PATH=/Users/dylanyeh/Dev/Projects/arboris-novel-v1.1.0-enhanced/backend/tests/p8/test_revision_to_nextgen_loop_v1.py
- FINAL_REVIEW_ARTIFACT=/Users/dylanyeh/Dev/Projects/arboris-novel-v1.1.0-enhanced/plane_import/audit/v3/AUTO-MACA-NS-P8-REVISION-TO-NEXTGEN-LOOP-001/AUTO-MACA-NS-P8-REVISION-TO-NEXTGEN-LOOP-001_proof.md
- DURABLE_OUTPUT_ROOT=/Users/dylanyeh/plane_import/audit/v3
- DURABLE_OUTPUT_ROOT=/Users/dylanyeh/Dev/Projects/arboris-novel-v1.1.0-enhanced/artifacts

dep_evidence:
- /Users/dylanyeh/Dev/Projects/arboris-novel-v1.1.0-enhanced/docs/arch/novel_system_progress_blueprint_brief_v1.md
- /Users/dylanyeh/Dev/Projects/arboris-novel-v1.1.0-enhanced/docs/taskmaps/novel_system_taskmap_brief_v1.md
- /Users/dylanyeh/Dev/Projects/arboris-novel-v1.1.0-enhanced/docs/arch/novel_system_evaluator_writingdesk_feedback_proof_v1.md

evidence:
- evidence_id: EVID-AUTO-MACA-NS-P8-REVISION-TO-NEXTGEN-LOOP-001-<UTC>
- artifact_path: /Users/dylanyeh/plane_import/audit/v3/AUTO-MACA-NS-P8-REVISION-TO-NEXTGEN-LOOP-001/AUTO-MACA-NS-P8-REVISION-TO-NEXTGEN-LOOP-001_proof.md
- artifact_path: /Users/dylanyeh/plane_import/audit/v3/AUTO-MACA-NS-P8-REVISION-TO-NEXTGEN-LOOP-001/AUTO-MACA-NS-P8-REVISION-TO-NEXTGEN-LOOP-001_run.json
- artifact_path: /Users/dylanyeh/plane_import/audit/v3/AUTO-MACA-NS-P8-REVISION-TO-NEXTGEN-LOOP-001/AUTO-MACA-NS-P8-REVISION-TO-NEXTGEN-LOOP-001_command.log
- verify_command: bash -lc './.venv/bin/python -m pytest --no-cov -q backend/tests/p8/test_revision_to_nextgen_loop_v1.py backend/tests/prompt_engine/test_e2e_full_loop_v1.py backend/tests/writingdesk/test_evaluator_writingdesk_feedback_proof_v1.py'
- expected_marker: RESULT=PASS
- plane_comment_permalink: <pending>

commit: <pending>
tag: AUTO-MACA-NS-P8-REVISION-TO-NEXTGEN-LOOP-001-evidence-<UTC>

rollback:
- no repository mutation beyond taskcard and closeout docs in this phase-decision card
- keep next-generation loop disabled until this card is explicitly executed
