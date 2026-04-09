# Novel System Phase 1 Boundary Freeze v1

## What This Freezes
- default architecture-navigation substrate: `runtime-core` GitNexus mirror
- canonical module lookup surface: `docs/ssot/novel_system_module_registry_active_v1.json`
- canonical runtime prompt lookup surface: `docs/ssot/novel_system_runtime_prompt_locator_v1.json`

## Default Navigation Order
1. Query the `runtime-core` mirror first.
2. Resolve the result through `scripts/tools/ns_module_locator_v1.py` or `novel_system_module_registry_active_v1.json`.
3. Use `docs/module_maps/*` only as legacy input or reconciliation evidence.
4. Use direct grep as a fallback, not as the primary architecture index.

## Frozen High-Value Modules
### Orchestrator
- registry id: `ns.orchestrator`
- primary owners:
  - `backend/app/api/routers/orchestrator.py`
  - `backend/app/services/orchestrator_service.py`
- prompt dependency:
  - consumes runtime prompt `writing` through `backend/app/services/prompt_service.py`
- frontend/API surface:
  - `frontend/src/api/orchestrator.ts`
  - `frontend/src/stores/orchestrator.ts`

### StoryEngine
- registry id: `ns.story_engine`
- primary owners:
  - `backend/app/api/routers/story_engine.py`
  - `backend/app/api/routers/story_debug.py`
  - `backend/app/services/story_engine_service.py`
  - `backend/app/services/story_engine/*`
- prompt surface:
  - internal prompt assembly in `story_engine_service.py`
  - internal consume-only helper in `backend/app/services/story_engine/prompt_orchestrator.py`

### PromptEngine
- registry id: `ns.prompt_engine`
- primary owners:
  - `backend/app/api/routers/prompt_engine.py`
  - `backend/app/services/prompt_service.py`
  - `backend/app/services/prompt_engine/*`
  - `backend/app/data/prompt_blueprints.py`
  - `backend/prompts/*`
  - `knowledge_hot_core/*`
- key runtime split:
  - runtime assets: `backend/prompts/*.md`, `knowledge_hot_core/**/*`
  - reference library: `backend/prompts/220个/**/*`

### Worldbook
- registry id: `ns.worldbook`
- primary owners:
  - `backend/app/api/routers/worldbook.py`
  - `backend/app/api/routers/worldbook_engine.py`
  - `backend/app/services/worldbook_service.py`
  - `backend/app/repositories/worldbook_repository.py`
- downstream consumer:
  - `ns.story_engine`

### Author Experience
- registry id: `ns.author_experience`
- scope:
  - WritingDesk snapshot consumption
  - OpenClaw assistant plan generation
- primary owners:
  - `backend/app/services/writingdesk/*`
  - `backend/app/api/writingdesk_snapshot_api_v1.py`
  - `backend/app/services/openclaw_assistant_service.py`
  - `backend/app/api/routers/openclaw_assistant.py`
  - `frontend/src/api/writingdeskSnapshots.ts`
  - `frontend/src/api/openclawAssistant.ts`
  - `frontend/src/views/WritingDesk.vue`
  - `frontend/src/components/writing-desk/WDOpenClawAssistantPanel.vue`
- prompt dependency:
  - consumes hotcore prompt blocks from PromptEngine

## Hard Facts Confirmed in This Freeze
- `runtime-core` mirror is cleaner than direct canonical indexing for architecture navigation.
- `runtime-with-tools` remains useful for ops/debug, but it is too tools-heavy to be the default architecture index.
- `gitnexus_enablement_entry_v1.sh` now wraps `query`, `context`, and `impact`, not only setup/status commands.
- `scripts/tools/ns_module_locator_v1.py` now provides a single CLI entrypoint for module code-path, prompt, UI, test, and dependency lookup against the frozen registry.
- `ns_module_locator_v1.py` now supports reverse path lookup, so `frontend/src/views/WritingDesk.vue` or `backend/prompts/writing.md` can be resolved back to an owning module without guessing the module id first.
- `ns_module_locator_v1.py` resolves both prompt blueprint sets and internal prompt assembly paths, so `PromptEngine` and `StoryEngine` no longer stop at opaque `internal.*` references.
- `ns_module_locator_v1.py` now surfaces process entrypoints for `Orchestrator` and `Author Experience`, including `frontend -> api -> service` flow anchors.
- `WritingDesk` snapshot consumption now has a dedicated frontend API wrapper at `frontend/src/api/writingdeskSnapshots.ts`, so the snapshot-read flow is no longer backend-only in the frozen registry.
- Codex session MCP still does not see the indexed repos. Current architecture navigation is CLI-verified, not MCP-verified.
- Runtime prompt aliases for `skill_tree.md`, `hooks_top3.md`, and `golden_lines.md` now exist under `backend/prompts/` and are covered by `backend/tests/test_prompt_service.py`.
- `frontend/src/stores/promptModules.ts` now consumes the live PromptEngine API surface through `frontend/src/api/promptModules.ts`, and that wiring is covered by `frontend/tests/unit/promptModules.spec.ts`.
- `backend/app/api/routers/worldbook.py:/entities/{entity_id}/context` now returns service-backed `recent_notes` and `related_rag_snippets`, and that wiring is covered by `backend/tests/test_worldbook_service.py`.

## Architecture Gaps This Freeze Does Not Hide
### Worldbook drift
- `WorldbookService.get_context` is repository-backed for project-scoped entity grouping, but NovelMemory/RAG enrichment is still intentionally empty.
- `get_entity_context` now performs entity-linked-first RAG retrieval with worldbook filters, hint fallback, and a typed response contract that surfaces retrieval provenance.
- Worldbook entity context retrieval is still runtime-composed from entity metadata and query terms; it is not yet a precomputed or snapshot-stable entity-link contract.

## Immediate Next Moves
1. Promote the current typed entity context response into a stronger entity-link contract with precomputed or snapshot-stable retrieval semantics.
2. Extend the registry from these 5 modules to the remaining module families only after the runtime-core mirror continues to stay clean.
