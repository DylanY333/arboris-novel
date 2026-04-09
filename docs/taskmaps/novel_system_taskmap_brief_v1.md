# Novel System Taskmap Brief v1

Last updated: 2026-03-19

## Current Scheduling Truth

- `P9-A1=PASS_SEALED`
- `P9-A2_PROPOSAL=PASS_SEALED`
- `CHANGE_ID=add-p9-a2-quality-engine`
- `P9-A2_PROPOSAL_INTEGRATION_COMMIT=3032de8c65c1972a65c110157eb9f98db03151af`
- `NEXT_PHASE=P9-A2-IMPL-DECISION`
- `NEXT_LEGAL_PRODUCT_CARD=AUTO-MACA-NS-P9-A2-QUALITY-ENGINE-IMPL-001`
- `DECISION_TYPE=proposal_promoted_to_impl_candidate`
- This replaces only the active scheduling decision surface and does not reopen older sealed implementation truth.

## Done / Sealed

- Control-plane hardening and alignment track is complete enough for this product wave.
- WritingDesk feedback snapshot canonicalization is complete enough to treat snapshot as canonical feedback truth.
- `AUTO-MACA-NS-WRITINGDESK-FEEDBACK-RUNTIME-CLOSURE-P7-001` is complete enough to treat the WritingDesk revision surface as a single-source snapshot closure.
- `AUTO-MACA-NS-DATAINGEST-AUTHOR-IMPORT-RUNTIME-CLOSURE-001` is complete enough to treat the NovelImport manual trigger and runtime chain panel as the author-facing DataIngest closure proof.

## Rerank-Driving Layers

- `WritingDesk`
- `Orchestrator`
- `PromptEngine`
- `StoryEngine`
- `Evaluator`
- `DataIngest`

Observed but not rerank-driving:

- `DBQA`

## Current Card Order

1. `AUTO-MACA-NS-P9-A2-QUALITY-ENGINE-IMPL-001`
2. Treat `P9-A2` implementation as the single legal next phase target after the sealed `P9-A2` proposal.
3. Do not reopen sealed `P8` or `P9-A1` work through scheduling drift.

## Resolved Retirement

- `NS-DATA-INGEST-NOVEL-DECOMP-RUNTIME-CHAIN-001`
  - reason: `repo_truth_already_proven`
  - do not reopen it as an implementation card
- `AUTO-MACA-NS-DATAINGEST-AUTHOR-IMPORT-RUNTIME-CLOSURE-001`
  - reason: `repo_truth_proven_author_facing_import_closure`
  - do not reopen it unless runtime proof regresses

## Forbidden Now

- new control-plane family
- new skill family
- OpenMemory-dependent task
- DBQA deepening
- prompt expansion unrelated to proven mainline gaps
- any next-gen loop enablement
- reopening retired `novel_decomp` implementation work

## Candidate Source Lock

Candidate pool may only be built from:

- this brief
- explicitly referenced existing task IDs inside `docs/ssot/novel_system_mainline_runtime_walkthrough_v1.json`

Forbidden candidate sources:

- legacy taskmaps
- `docs/module_maps/*`
- `plane_import/*`
- prose-only historical assumptions
- ad hoc inferred task IDs

## Next Card Boundary

Current legal next card:

- `AUTO-MACA-NS-P9-A2-QUALITY-ENGINE-IMPL-001`

Current reason:

- `P9-A1` is already sealed as the first gate
- `P9-A2` proposal is sealed and strict-validated
- the next legal move is implementation decision execution, not another proposal or a reopen of `P8`
- `NEXT_PHASE=P9-A2-IMPL-DECISION`

## Scheduling Supersession Note

Older walkthrough material, frozen briefs, and stale taskmap references may still name `NS-DATA-INGEST-NOVEL-DECOMP-RUNTIME-CHAIN-001` as the next step. This brief supersedes those stale references for active scheduling.
