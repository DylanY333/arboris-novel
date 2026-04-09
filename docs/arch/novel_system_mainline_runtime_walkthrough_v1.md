# Novel System Mainline Runtime Walkthrough v1

Scope: post-P7 repo-truth reconciliation used to retire stale corrective targets and rerank the next legal product card.

Hard rules:
- No runtime evidence = nonexistent
- Mainline repairs must carry an invariant
- One wave closes one gap

## Layer Matrix

| Layer | Owner | Status | Runtime entrypoint | Next corrective target |
| --- | --- | --- | --- | --- |
| WritingDesk | `ns.writingdesk` | `proven` | `/api/writingdesk/snapshots/{snapshot_id}` | none |
| Orchestrator | `ns.orchestrator` | `proven` | `/api/orchestrator/run` | none |
| PromptEngine | `ns.prompt_engine` | `proven` | `PromptService.get_prompt(...)` | none |
| StoryEngine | `ns.story_engine` | `proven` | `/api/story/chapter` | none |
| Evaluator | `ns.evaluator` | `proven` | `EvaluationService.evaluate_chapter(...)` | none |
| DBQA | `ns.dbqa` | `proven` | `/api/dbqa/health-matrix` | none |
| DataIngest | `ns.data_ingest` | `partial` | `/api/import/extract/{import_id}` | `RERANK_BLOCKED` |

## Runtime Facts

### 1. WritingDesk
- Runtime entrypoints:
  - `backend/app/api/writingdesk_snapshot_api_v1.py:55`
  - `backend/app/services/writingdesk/consume_snapshot_v1.py:6`
  - `backend/app/services/writingdesk/snapshot_viewmodel_v1.py:8`
- Upstream inputs:
  - `snapshot_id`
  - `snapshot_sha256`
  - `rendered.generation_result`
  - `rendered.evaluation_preview`
- Downstream outputs:
  - `revision_checklist`
  - `revision_prompt`
  - `publish_revision_bundle`
  - snapshot viewmodel
- Runtime proof:
  - `type=command`
  - `location=backend/tests/writingdesk/test_evaluator_writingdesk_feedback_proof_v1.py`
  - `invocation=./.venv/bin/python -m pytest --no-cov -q backend/tests/writingdesk/test_evaluator_writingdesk_feedback_proof_v1.py backend/tests/prompt_engine/test_e2e_full_loop_v1.py`
  - `evidence_ref=PASS on 2026-03-18; canonical snapshot feedback closes into revision_checklist as the primary sink, with same-source secondary sinks`
- Proven links:
  - `payload_v3.evaluator_context -> canonical snapshot -> revision_checklist`
  - canonical snapshot -> `revision_prompt`
  - canonical snapshot -> `publish_revision_bundle`
  - snapshot API -> `read_snapshot_v1` -> `build_snapshot_viewmodel`
- Broken links:
  - none in the current repo-truth evidence set

### 2. Orchestrator
- Runtime entrypoints:
  - `backend/app/api/routers/orchestrator.py:18`
  - `backend/app/services/orchestrator_service.py:88`
- Upstream inputs:
  - `OrchestratorJob`
  - prompt/story generation context
- Downstream outputs:
  - `OrchestratorResult`
  - evaluation trace via `_safe_evaluate`
- Runtime proof:
  - `type=command`
  - `location=backend/app/services/orchestrator_service.py:88`
  - `invocation=./.venv/bin/python -m pytest --no-cov -q backend/tests/test_orchestrator_service.py`
  - `evidence_ref=PASS on 2026-03-18; orchestrator run path exercises evaluator handoff`
- Proven links:
  - Orchestrator -> Evaluator via `backend/app/services/orchestrator_service.py:145`

### 3. PromptEngine
- Runtime entrypoints:
  - `backend/app/services/prompt_service.py:43`
  - `backend/app/api/routers/prompt_engine.py:41`
- Upstream inputs:
  - prompt name / module id
  - hotcore prompt composition inputs
- Downstream outputs:
  - resolved prompt text
  - prompt blocks consumed by StoryEngine / Writer flows
- Runtime proof:
  - `type=command`
  - `location=backend/app/services/prompt_service.py:43`
  - `invocation=./.venv/bin/python -m pytest --no-cov -q backend/tests/prompt_engine/test_prompt_orchestrator_hotcore_v1.py`
  - `evidence_ref=PASS on 2026-03-18; prompt/hotcore orchestration remains executable`
- Proven links:
  - PromptEngine -> StoryEngine payload assembly

### 4. StoryEngine
- Runtime entrypoints:
  - `backend/app/api/routers/story_engine.py:45`
  - `backend/app/services/story_engine_service.py:319`
- Upstream inputs:
  - chapter payload
  - prompt/orchestrator context
- Downstream outputs:
  - chapter generation response
  - payload trace / orchestrator trace
- Runtime proof:
  - `type=command`
  - `location=backend/app/services/story_engine_service.py:319`
  - `invocation=./.venv/bin/python -m pytest --no-cov -q backend/tests/story_engine/test_story_engine_service_pipeline.py`
  - `evidence_ref=PASS on 2026-03-18; story engine chapter pipeline remains executable`
- Proven links:
  - StoryEngine <- PromptEngine proven
  - StoryEngine -> Evaluator proven through orchestrator-mediated path

### 5. Evaluator
- Runtime entrypoints:
  - `backend/app/services/evaluation_service.py:99`
  - `backend/app/api/routers/writer.py:397`
  - `backend/app/services/novel_service.py:438`
- Upstream inputs:
  - generated chapter content / evaluation payload
- Downstream outputs:
  - `EvaluationResult`
  - canonical snapshot feedback surface
  - persisted `ChapterEvaluation`
- Runtime proof:
  - `type=command`
  - `location=backend/tests/writingdesk/test_evaluator_writingdesk_feedback_proof_v1.py`
  - `invocation=./.venv/bin/python -m pytest --no-cov -q backend/tests/writingdesk/test_evaluator_writingdesk_feedback_proof_v1.py backend/tests/prompt_engine/test_e2e_full_loop_v1.py`
  - `evidence_ref=PASS on 2026-03-18; evaluator-derived payload_v3.evaluator_context is proven to feed canonical snapshot feedback consumed by WritingDesk`
- Proven links:
  - EvaluationService output -> `payload_v3.evaluator_context`
  - `payload_v3.evaluator_context` -> `rendered.evaluation_preview`
  - `rendered.evaluation_preview` -> WritingDesk revision surface
- Broken links:
  - none in the current repo-truth evidence set

### 6. DBQA
- Runtime entrypoints:
  - `backend/app/api/routers/dbqa.py:18`
  - `backend/app/services/dbqa_runtime_service.py:34`
- Upstream inputs:
  - provider health probe request
- Downstream outputs:
  - `DBQAHealthMatrixRead`
  - per-provider health entry
- Runtime proof:
  - `type=command`
  - `location=/api/dbqa/health-matrix`
  - `invocation=./.venv/bin/python -m pytest --no-cov -q backend/tests/api/test_dbqa_routes.py`
  - `evidence_ref=PASS on 2026-03-18; DBQA route and runtime service respond`
- Proven links:
  - route -> runtime service -> response schema
- Notes:
  - observed/proven adjunct capability; not rerank-driving

### 7. DataIngest
- Runtime entrypoints:
  - `backend/app/api/routers/import_and_extraction.py:46`
  - `backend/app/services/novel_import_service.py:224`
- Upstream inputs:
  - raw uploaded novel content
  - extraction options
- Downstream outputs:
  - extraction result payload
  - novel decomp runtime metadata
  - canonical ingest report
- Runtime proof:
  - `type=command`
  - `location=backend/app/services/novel_import_service.py:224`
  - `invocation=./.venv/bin/python -m pytest --no-cov -q backend/tests/test_novel_import_novel_decomp_runtime_chain.py backend/tests/test_novel_import_progress.py backend/tests/test_novel_import_partial.py backend/tests/test_novel_import_mapping.py backend/tests/test_novel_decomp_engine.py backend/tests/services/ingest/test_decomp_to_rag_adapter.py`
  - `evidence_ref=PASS on 2026-03-18; current truth repo proves _perform_extraction -> _run_novel_decomp_runtime_chain -> run_ingest_pipeline for the scoped novel_decomp chain`
- Proven links:
  - import upload -> `_perform_extraction` -> extraction result persistence
  - `_perform_extraction` -> `_run_novel_decomp_runtime_chain`
  - `decompose_novel -> adapt_decomposition_output -> run_ingest_pipeline`
- Broken links:
  - DataIngest is not globally proven beyond the scoped `novel_decomp` chain in the current evidence set
- Next corrective target:
  - `RERANK_BLOCKED`

## Contradictions And Confirmations
- `AUTO-MACA-NS-WRITINGDESK-FEEDBACK-RUNTIME-CLOSURE-P7-001` is repo-truth proven and must not be reopened.
- `ns.data_ingest:novel_decomp` is repo-truth proven as a scoped subdomain and must be retired from active selection.
- `DataIngest` remains `partial` at layer scope because the current evidence only proves the scoped `novel_decomp` chain, not broader layer closure.
- DBQA remains surfaced/proven but cannot drive `NEXT_LEGAL_PRODUCT_CARD`.
- Under the locked candidate sources, no surviving existing task ID legally represents the remaining unresolved layer-wide DataIngest gap, so rerank must fail closed.
