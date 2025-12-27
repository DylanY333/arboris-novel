# WritingDesk Consume Snapshot Contract v1 (READ-ONLY)

## Canonical Snapshot Source
The WritingDesk SHALL consume the snapshot object produced by:
- app.services.prompt_engine.e2e_full_loop_v1.run_full_loop

Canonical snapshot identity:
- task_id MUST equal "NS-PE-911-E2E-FullLoop-v1"

## Allowed Read Fields (Whitelist)
WritingDesk MAY read only the following fields:
- snapshot.task_id
- snapshot.sha256
- snapshot.payload_v3
- snapshot.rendered
- snapshot.rendered.revision_suggestions
- snapshot.rendered.evaluator_hints
- snapshot.meta
- snapshot.meta.prompt_blocks_result
- snapshot.meta.hotcore_orchestrator

## Explicitly Forbidden Actions
WritingDesk MUST NOT:
- Mutate any snapshot field (top-level or nested)
- Recompute sha256 or any derived hash
- Re-run or re-render prompt blocks
- Call PromptEngine / Evaluator / LLM / Orchestrator at runtime
- Write back any values into payload_v3 or rendered content

## Versioning and Backward Compatibility
- task_id is the version selector.
- If task_id is not recognized, WritingDesk MUST treat the snapshot as incompatible.
- Backward-compatible reads MUST be limited to the whitelist above.
- Adding new readable fields requires a new contract version (do not modify this file).
- Missing rendered.hints fields MUST be treated as N/A.

## Rendered Hint Types
- rendered.revision_suggestions MUST be list[string] (may be empty).
- rendered.evaluator_hints MUST be list[string] (may be empty).

## Hint Handling (MUST NOT)
- WritingDesk MUST NOT recompute, derive, or transform hints.
- WritingDesk MUST NOT write any hint data back to the snapshot.

## Error Handling
If snapshot is missing or invalid:
- Return a deterministic error state to the UI.
- Do not attempt to recover by recomputing or re-fetching.
If task_id mismatches:
- Return a deterministic "version_mismatch" state.
- Do not attempt any fallback or transformation.
