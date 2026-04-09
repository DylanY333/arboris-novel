# Novel System Architecture Inventory v1

Captured from canonical repo on macA:
- repo: `/Users/dylanyeh/Dev/Projects/arboris-novel-v1.1.0-enhanced`
- branch: `codex/maca-vnext-freeze-canonical`
- date: `2026-03-15`

## 1. Observed Structure Facts

Current runtime and asset volume observed during baseline:

| Area | Observed file count |
|---|---:|
| `backend/app/services` | 423 |
| `backend/app/schemas` | 125 |
| `backend/prompts` | 234 |
| `task_registry` | 11 |
| `frontend/src/api` | 28 |
| `frontend/src/views` | 43 |
| `docs/module_maps` | 22 |
| `artifacts/e2e_longform_mission_v5` | 14 |
| `artifacts/e2e_longform_mission_v5_corrective_rollout_v2` | 9 |

This is not a small repo with one missing README. It is a large system whose runtime, governance, and reference assets have grown in parallel.

## 2. Why the Architecture Feels Non-Modular

The current navigation problem comes from four classification systems coexisting without one shared index:

1. Runtime code tree
- `backend/app/services/*`
- `backend/app/schemas/*`
- `frontend/src/api/*`
- `frontend/src/views/*`

2. Runner-era module maps
- `docs/module_maps/module1_data_reconciliation_v1.md`
- `docs/module_maps/module3_orchestrator_reconciliation_v1.md`
- `docs/module_maps/module4_storyengine_reconciliation_v1.md`
- `docs/module_maps/module6_promptengine_reconciliation_v1.md`
- `docs/module_maps/module12_writingdesk_reconciliation_v1.md`

3. Prompt and knowledge asset layers
- runtime prompt surface: `backend/prompts/*.md`
- reference prompt library: `backend/prompts/220个/*`
- task-driven registries: `task_registry/novel_engine_registry_v1.json`, `task_registry/voice_registry_v1.json`

4. Governance and generated artifacts
- `artifacts/*`
- `docs/arch/*`
- `docs/contract/*`
- `docs/qa/*`

Result: modules exist, but the repo does not expose one place to resolve code paths, prompt ownership, contracts, and UI/API surfaces together.

## 3. High-Value Runtime Clusters Already Present

The repo already contains meaningful code clusters that should become first-class modules:

### Composition Engine
- Orchestrator:
  - `backend/app/services/rag/asr_validator_v1.py`
  - `backend/app/services/rag/query_planner_service.py`
  - `backend/app/services/rag/material_grouping_service.py`
  - `backend/app/services/rag/orchestrator_trace_builder.py`
  - `backend/app/services/rag/orchestrator_v3_service.py`
- StoryEngine:
  - `backend/app/services/story_engine/payload_builder.py`
  - `backend/app/services/story_engine/context_merge_service.py`
  - `backend/app/services/story_engine/prompt_orchestrator.py`
  - `backend/app/services/story_engine/story_auto_rag_service.py`
- PromptEngine:
  - `backend/app/services/prompt_engine/full_loop_v1.py`
  - `backend/app/services/prompt_engine/prompt_orchestrator_hotcore_v1.py`

### Data & Knowledge
- Worldbook:
  - `backend/app/services/worldbook/world_knowledge_normalizer.py`
  - `backend/app/services/worldbook/universe_pack_loader.py`
  - `backend/app/services/worldbook/worldbook_consistency_checker.py`
- RAG/ingest and related services are split between:
  - `backend/app/services/rag/*`
  - `backend/app/services/ingest/*`
  - `backend/app/services/ingest_pipeline.py`

### Author Experience
- Main views and UX surfaces:
  - `frontend/src/views/WritingDesk.vue`
  - `frontend/src/views/StoryEngineView.vue`
  - `frontend/src/views/rag/AuthorRagOrchestrator.vue`
  - `frontend/src/views/story/ContextInspectorView.vue`
  - `frontend/src/components/writing-desk/WDOpenClawAssistantPanel.vue`

### Governance & Release Truth
- Task and runtime contracts:
  - `task_registry/novel_engine_registry_v1.json`
  - `task_registry/voice_registry_v1.json`
- Review and QA artifacts:
  - `artifacts/e2e_longform_mission_v5/*`
  - `artifacts/e2e_longform_mission_v5_corrective_rollout_v2/*`
  - `artifacts/qa/openclaw_prompt_governance_v2/*`

## 4. Prompt Asset Reality

Observed prompt surface:

### Runtime prompt candidates
- `backend/prompts/concept.md`
- `backend/prompts/screenwriting.md`
- `backend/prompts/writing.md`
- `backend/prompts/evaluation.md`
- `backend/prompts/extraction.md`
- `backend/prompts/outline.md`
- `backend/prompts/character_extraction.md`
- `backend/prompts/world_extraction.md`

### Reference-only prompt library
- `backend/prompts/220个/*`

### Governance prompt artifacts
- `artifacts/e2e_longform_mission_v5/prompts/all_prompts_used_manifest_v1.json`
- `artifacts/qa/openclaw_prompt_governance_v2/openclaw_prompt_governance_review_packet_v2.json`
- `scripts/tools/build_chatgpt_review_packet_v1.py`
- `scripts/tools/build_chatgpt_review_packet_rollout_v1.py`

## 5. Architecture Gaps Confirmed in Baseline

### Gap A: Prompt overlay refs are registry-only
`task_registry/novel_engine_registry_v1.json` references:
- `prompt_overlays/explosive_investigation_v1.json`
- `prompt_overlays/rules_cognitive_survival_v1.json`
- `prompt_overlays/comic_rule_disruption_v1.json`
- `prompt_overlays/emotional_status_ascent_v1.json`

No matching overlay files were found in the canonical repo during baseline inspection.

### Gap B: GitNexus is not ready
- GitNexus MCP reported no indexed repos.
- macA did not have a `gitnexus` binary available.
- `npx` exists on macA, so enablement is feasible, but not yet complete.

### Gap C: OpenSpec exists as files, not as ready CLI workflow
- `openspec/` tree exists and contains active specs and changes.
- `openspec` command was not available directly on macA during baseline inspection.
- Proposal files can still be authored manually, but validation workflow needs its own enablement path.

## 6. Bounded Context Mapping to Freeze

The architecture should stop presenting modules as an informal spread and instead freeze these five contexts:

1. `Data & Knowledge`
2. `Composition Engine`
3. `Author Experience`
4. `Governance & Release Truth`
5. `Platform & Runtime`

This freeze is not a file move yet. It is the navigation contract that later file moves must obey.
