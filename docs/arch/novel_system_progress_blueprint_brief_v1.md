# Novel System Progress Blueprint Brief v1

Last updated: 2026-03-19

PHASE_CLOSEOUT_STATUS=SEALED

## Current Mainline

`WritingDesk -> Orchestrator -> PromptEngine -> StoryEngine -> Evaluator -> WritingDesk feedback`

This remains the only proven product mainline from the completed wave.

## Locked Current Truth

- Control-plane work is converged enough for governed execution and is paused for this wave.
- `AUTO-MACA-NS-WRITINGDESK-FEEDBACK-CANONICAL-SNAPSHOT-001-v1.1` is complete/sealed.
- `AUTO-MACA-NS-WRITINGDESK-FEEDBACK-RUNTIME-CLOSURE-P7-001` is complete at the revision-surface boundary.
- `AUTO-MACA-NS-DATAINGEST-AUTHOR-IMPORT-RUNTIME-CLOSURE-001` is complete at the author-facing import boundary.
- Canonical feedback truth is snapshot-first:
  - snapshot identity comes from the writer
  - `payload_v3.evaluator_context` is canonicalized into snapshot feedback
  - WritingDesk consumes canonical snapshot shape
  - DB/API fallback is fail-closed
- Runtime closure proven in the current wave:
  - `payload_v3.evaluator_context -> rendered.evaluation_preview -> revision_checklist`
  - `revision_prompt` and `publish_revision_bundle` remain same-source secondary sinks
  - `next_gen_seed` remains present but disabled and unconsumed
- `ns.dbqa` is surfaced/proven and remains outside the rerank-driving set.
- `ns.data_ingest:novel_decomp` is now repo-truth proven as a scoped subdomain:
  - `_perform_extraction -> _run_novel_decomp_runtime_chain -> run_ingest_pipeline`
  - the stale implementation card must not be reopened
- `DataIngest` is now proven at the current mainline evidence scope:
  - `NovelImport.vue` exposes a real manual trigger for `pending` imports
  - `/api/import/upload -> /api/import/extract/{import_id} -> /api/import/extractions/{import_id}` is route-proven
  - `extraction_result.novel_decomp` is rendered back into the author-facing runtime chain panel
  - completed imports without `novel_decomp` proof now fail closed in the UI

## Current Product Judgment

- The system is no longer blocked by control-plane drift.
- The evaluator-derived feedback path is closed into the WritingDesk revision surface.
- The scoped `novel_decomp` runtime chain is proven and retired from active selection.
- The remaining author-facing `DataIngest` gap is now closed at the import surface.
- All rerank-driving layers are currently proven in the repo truth.
- The closeout result is sealed and the system now advances into a new phase decision.

## Rerank Outcome

Current rerank-driving layers:

- `WritingDesk=proven`
- `Orchestrator=proven`
- `PromptEngine=proven`
- `StoryEngine=proven`
- `Evaluator=proven`
- `DataIngest=proven`

Observed but not rerank-driving:

- `DBQA=proven`

Resolved retirement:

- `NS-DATA-INGEST-NOVEL-DECOMP-RUNTIME-CHAIN-001`
  - reason: `repo_truth_already_proven`
- `AUTO-MACA-NS-DATAINGEST-AUTHOR-IMPORT-RUNTIME-CLOSURE-001`
  - reason: `repo_truth_proven_author_facing_import_closure`

## P9 Active Decision

P9 scheduling truth is now driven by the sealed opening-engine system and the sealed quality-engine proposal.

### P9-A1 / P9-A2 Status

- `P9-A1｜Opening Engine System = PASS_SEALED`
- `P9-A2｜Quality Engine (Proposal Phase) = PASS_SEALED`
- `CHANGE_ID=add-p9-a2-quality-engine`
- `P9-A2_PROPOSAL_INTEGRATION_COMMIT=3032de8c65c1972a65c110157eb9f98db03151af`
- `STRICT_VALIDATE_GATE=PASS`
- `RUNTIME_IMPACT=NONE`

### Gate Ordering

- `P9-A1 = first gate`
- `P9-A2 = second gate`
- `opening-quality pass != quality pass`
- `quality gate = second-layer fail-closed gate`

### Active Scheduling Decision

- `NEXT_PHASE=P9-A2-IMPL-DECISION`
- `NEXT_LEGAL_PRODUCT_CARD=AUTO-MACA-NS-P9-A2-QUALITY-ENGINE-IMPL-001`
- `DECISION_TYPE=proposal_promoted_to_impl_candidate`

This replaces only the active scheduling decision surface. It does not reopen or reinterpret older sealed `P8` or `P9-A1` implementation truth.

## Deferred Outside Current Decision

- DBQA deepening
- new control-plane families
- new skill families
- OpenMemory-dependent work
- spec-led expansion (`TOON`, `Context Engineering`, `System Soul`, `Worldbook provenance`, `Multi-DB health matrix`)

## Update Rule

After each mainline product card or phase decision seals:

1. Update this brief.
2. Update `docs/taskmaps/novel_system_taskmap_brief_v1.md`.
3. Keep scheduling truth aligned with current repo runtime evidence.
