# Novel System Full Landscape Blueprint v1

Current Gate: `PASS`

This document is the "whole picture" reading layer for the main repo. It sits above the module registry, taskmap, and runtime Docker truth and answers four questions directly:

1. What is the main runtime chain?
2. Which code folders and prompts actually matter?
3. Which capabilities are implemented, building, planned, or legacy?
4. What should steady-state development look like after authority convergence?

See also:
- `docs/arch/novel_system_architecture_atlas_v1.md`
- `docs/taskmaps/novel_system_expanded_taskmap_v1.md`
- `docs/ssot/novel_system_module_code_prompt_map_v1.json`
- `docs/ssot/novel_system_runtime_docker_truth_v1.json`
- `docs/arch/novel_system_legacy_deprecation_matrix_v1.md`

## 1. Main Runtime Spine

The novel-generation mainline is not "all modules equally." It is this spine:

1. `ns.writingdesk`
2. `ns.orchestrator`
3. `ns.prompt_engine`
4. `ns.story_engine`
5. `ns.evaluator`
6. `ns.writingdesk` feedback loop

Primary code anchors:
- `frontend/src/views/WritingDesk.vue`
- `backend/app/api/routers/openclaw_assistant.py`
- `backend/app/api/writingdesk_snapshot_api_v1.py`
- `backend/app/services/orchestrator_service.py`
- `backend/app/data/prompt_blueprints.py`
- `backend/app/services/prompt_service.py`
- `backend/app/services/story_engine_service.py`
- `backend/app/services/evaluation_service.py`

### Mainline prompts by use case

#### Ideation / concept framing
- `backend/prompts/concept.md`
- Used via `backend/app/data/prompt_blueprints.py` -> `backend/app/services/prompt_service.py`

#### Novel outline / chapter outline
- `backend/prompts/outline.md`
- `knowledge_hot_core/outline/o1-chapter-goal.md`
- `knowledge_hot_core/outline/o2-conflict-ladder.md`
- `knowledge_hot_core/outline/o3-end-hook.md`
- `knowledge_hot_core/outline/o4-character-cost.md`
- `knowledge_hot_core/outline/o5-world-constraint.md`
- `knowledge_hot_core/outline/o6-pacing-ratio.md`
- These are the most relevant assets for "generate outline" rather than final prose.

#### Main novel prose / scene drafting
- `backend/prompts/writing.md`
- `backend/prompts/screenwriting.md`
- `knowledge_hot_core/scene/s1-opening-hook.md`
- `knowledge_hot_core/scene/s2-conflict-progress.md`
- `knowledge_hot_core/scene/s3-turning-point.md`
- `knowledge_hot_core/scene/s4-emotion-curve.md`
- `knowledge_hot_core/scene/s5-info-density.md`
- `knowledge_hot_core/scene/s6-scene-closure.md`
- `knowledge_hot_core/technique/t1-dialogue-conflict.md`
- `knowledge_hot_core/technique/t2-foreshadow-plant.md`
- `knowledge_hot_core/technique/t3-foreshadow-payoff.md`
- `knowledge_hot_core/technique/t4-structural-twist.md`
- `knowledge_hot_core/technique/t5-tension-amplify.md`

#### Evaluation / revision / "de-AI taste" pressure
- `backend/prompts/evaluation.md`
- `backend/prompts/golden_lines.md`
- `backend/prompts/hooks_top3.md`
- `backend/prompts/skill_tree.md`
- `knowledge_hot_core/revision/r1-hook-fix.md`
- `knowledge_hot_core/revision/r2-pacing-compress.md`
- `knowledge_hot_core/revision/r3-conflict-clarify.md`
- `knowledge_hot_core/revision/r4-emotion-repair.md`
- `knowledge_hot_core/revision/r5-clarity-fix.md`

This means "de-AI taste" is currently not a single surfaced module. It is a cross-cutting prompt + evaluator + revision layer spread across PromptEngine, Evaluator, and WritingDesk.

#### Ingest / extraction / book decomposition
- `backend/prompts/extraction.md`
- `backend/prompts/character_extraction.md`
- `backend/prompts/world_extraction.md`
- Primary code path:
  - `backend/app/services/ingest/novel_decomp_engine.py`
  - `backend/app/services/ingest/decomp_to_rag_adapter.py`

#### Reference-only prompt library
- `backend/prompts/220个/*`
- Status: `reference_only`
- Do not treat as runtime canonical prompt root.

## 2. The 12 Surfaced Modules

These are the surfaced modules in the active registry. Surfaced does not mean equally mature.

### Runtime core
- `ns.orchestrator`
  - Status: `surfaced`, `runtime_core`, `proven`
  - Role: routes author intent into prompt/story generation
- `ns.prompt_engine`
  - Status: `surfaced`, `runtime_core`, `proven`
  - Role: owns runtime prompt roots and hotcore block assembly
- `ns.story_engine`
  - Status: `surfaced`, `runtime_core`, `proven`
  - Role: generates scene/chapter draft from structured payload

### Author-facing surface
- `ns.writingdesk`
  - Status: `surfaced`, `authoring_surface`, `proven`
  - Role: author workspace, assistant panel, snapshot consumption, revision loop

### Data & knowledge
- `ns.worldbook`
  - Status: `surfaced`, `runtime_support`, `proven`
- `ns.character`
  - Status: `surfaced`, `runtime_support`, `proven`
- `ns.data_ingest`
  - Status: `surfaced`, `runtime_support`, `partial`
  - Important truth: `novel_decomp` belongs here, but end-to-end runtime chain is still not fully proven
- `ns.template`
  - Status: `surfaced`, `runtime_support`, `partial`
- `ns.evaluator`
  - Status: `surfaced`, `runtime_support`, `partial`

### Platform / governance / observability
- `ns.dbqa`
  - Status: `surfaced`, `runtime_support`, `proven`
  - Current shape: read-only runtime health matrix plus product iteration track
- `ns.debug_observability`
  - Status: `surfaced`, `debug_surface`, `proven`
- `ns.governance_multichat`
  - Status: `surfaced`, `runtime_support`, `partial`
  - Important truth: still registry/spec oriented, not a rich runtime entrypoint

## 3. Adjunct Capabilities Beyond the 12 Modules

These exist in the product repo but are not represented as first-class surfaced modules in the 12-module registry.

### Implemented or materially present
- `Chat Assistant`
  - Paths:
    - `backend/app/api/routers/chat_assistant.py`
    - `backend/app/services/chat_assistant_service.py`
    - `frontend/src/views/ChatAssistant.vue`
  - Tests:
    - `backend/tests/test_chat_assistant_service.py`
  - Status: `implemented`
  - Role: intent-driven helper around token summary, evaluation summary, resource plan, batch status

- `Resource Planner / ResourceBinder`
  - Paths:
    - `backend/app/api/routers/resource_binder.py`
    - `backend/app/services/resource_binder_service.py`
    - `frontend/src/views/ResourcePlanner.vue`
  - Tests:
    - `backend/tests/test_resource_binder_service.py`
    - `backend/tests/test_resource_binder_token_meter.py`
  - Status: `implemented`
  - Role: planning and resource gap management

- `Token Meter / Token Dashboard`
  - Paths:
    - `backend/app/api/routers/token_meter.py`
    - `backend/app/services/token_meter_service.py`
    - `frontend/src/views/TokenDashboard.vue`
  - Tests:
    - `backend/tests/test_token_meter_service.py`
  - Status: `implemented`
  - Role: token/cost estimation and reporting

- `Model Council`
  - Paths:
    - `backend/app/api/routers/council.py`
    - `backend/app/services/model_council_service.py`
    - `frontend/src/views/CouncilPanel.vue`
  - Tests:
    - `backend/tests/test_model_council_service.py`
  - Status: `implemented_with_feature_flag`
  - Constraint: depends on `ENABLE_MODEL_COUNCIL`

- `DramaticGraph / Plot Structure`
  - Paths:
    - `backend/app/api/routers/dramatic.py`
    - `backend/app/services/dramatic_graph_service.py`
    - `backend/app/services/plot_structure_service.py`
    - `frontend/src/views/DramaticGraphView.vue`
    - `frontend/src/views/RelationshipGraphView.vue`
    - `frontend/src/views/PlotStructureView.vue`
  - Tests:
    - `backend/tests/test_dramatic_services.py`
    - `backend/tests/test_dramatic_meter_metadata.py`
  - Status: `implemented_support_surface`
  - Role: relation and plot graphing, not the main drafting spine

- `RAG Debug / Story Debug / Context Inspector`
  - Paths:
    - `backend/app/api/routers/rag_debug.py`
    - `backend/app/api/routers/story_debug.py`
    - `backend/app/services/story_engine/context_inspector_service.py`
    - `frontend/src/views/RAGDebugView.vue`
    - `frontend/src/views/rag/RAGDebugPanelV3.vue`
    - `frontend/src/views/story/ContextInspectorView.vue`
  - Status: `implemented_debug_surface`

- `RAG Author / Context Packet`
  - Paths:
    - `backend/app/api/routers/rag_author.py`
    - `backend/app/api/routers/context.py`
    - `backend/app/services/chapter_context_service.py`
    - `frontend/src/views/rag/AuthorRagOrchestrator.vue`
  - Status: `building`
  - Important truth: `/api/context/packet` still states it is a placeholder endpoint and names future MMR/SCQA/Anchor governance work.

- `Resource Library / Materials / Highlights / Batch Jobs`
  - Paths:
    - `backend/app/api/routers/resource_library.py`
    - `backend/app/api/routers/materials.py`
    - `backend/app/api/routers/highlights.py`
    - `backend/app/api/routers/batch_jobs.py`
    - `frontend/src/views/ResourceLibrary.vue`
    - `frontend/src/views/HighlightLibraryView.vue`
    - `frontend/src/views/BatchJobs.vue`
  - Tests:
    - `backend/tests/test_resource_library_service.py`
  - Status: `implemented_support_surface`

### Building / partial / proto
- `Inspiration Hub`
  - Paths:
    - `backend/app/api/routers/inspiration.py`
    - `backend/app/services/inspiration_service.py`
    - `backend/app/services/inspiration_capture_service.py`
    - `frontend/src/views/InspirationMode.vue`
    - `frontend/src/views/InspirationCaptureView.vue`
  - Tests:
    - `backend/tests/test_inspiration_service.py`
    - `backend/tests/test_inspiration_meter_metadata.py`
  - Status: `building`
  - Important truth: this is no longer "frontend-only myth." It has backend routes and services, but it is still not promoted into a first-class surfaced module.

- `Creative Graph`
  - Paths:
    - `backend/app/api/routers/creative.py`
    - `backend/app/services/creative_service.py`
  - Status: `building`
  - Role: inspiration branching, nodes, edges, idea evaluations

- `Rewrite Assistant`
  - Paths:
    - `backend/app/api/routers/rewrite.py`
    - `backend/app/services/rewrite_assistant_service.py`
    - `frontend/src/views/RewriteAssistantView.vue`
  - Status: `proto`
  - Important truth: current service is stub-based and not yet LLM-backed runtime sophistication

- `Voice Panel / Voice Intent`
  - Paths:
    - `backend/app/api/routers/voice.py`
    - `backend/app/services/voice_intent_service.py`
    - `frontend/src/views/VoiceCommandPanel.vue`
  - Status: `partial`

- `Story Graph`
  - Paths:
    - `backend/app/api/routers/story_graph.py`
    - `backend/app/services/story_graph_service.py`
  - Tests:
    - `backend/tests/test_story_graph_service.py`
  - Status: `partial`

## 4. Things You Remember That Are Not Actually Standalone Modules

### `sandbox`
- Status: `operational_only`
- What exists: artifact/temp-repo exclusion patterns and runner/automation safety boundaries
- What does not exist: no standalone surfaced "sandbox module" in the product architecture

### `engineering context`
- Status: `spec_backed_support_layer`
- Main spec:
  - `openspec/specs/system/context_engineering_spec.md`
- Runtime-adjacent code:
  - `backend/app/api/routers/context.py`
  - `backend/app/services/chapter_context_service.py`
- Meaning: it is a cross-cutting context contract, not a first-class surfaced module

### `外部資源搜索引擎`
- Status: `partial / distributed`
- Closest existing capabilities:
  - RAG retrieval: `backend/app/api/routers/rag_engine.py`, `backend/app/services/rag_engine_service.py`
  - Resource library: `backend/app/api/routers/resource_library.py`
  - Materials: `backend/app/api/routers/materials.py`
  - Context packet retrieval: `backend/app/api/routers/context.py`
- What was not found: no standalone surfaced "external web search engine module" in the main repo

### `去 AI 味`
- Status: `cross_cutting_building_layer`
- Main runtime assets:
  - `backend/prompts/golden_lines.md`
  - `backend/prompts/hooks_top3.md`
  - `backend/prompts/skill_tree.md`
  - `knowledge_hot_core/revision/*`
  - `knowledge_hot_core/scene/*`
  - `knowledge_hot_core/technique/*`
- Related future evaluators/specs:
  - `openspec/specs/eval/pattern_fit_scorer_spec.md`
  - `openspec/specs/eval/revision_advisor_spec.md`
  - `openspec/specs/eval/scene_quality_predictor_spec.md`
- Meaning: it is currently implemented as prompts + hotcore + evaluator/revision design pressure, not a single product module

## 5. Planned or Spec-Led Domains Still Outside the Stable Runtime

These are real parts of the blueprint, but they are not all equally implemented.

### Spec-led and important
- `Context Engineering`
  - `openspec/specs/system/context_engineering_spec.md`
- `TOON Format / JSON->TOON`
  - `openspec/specs/system/toon_format_spec.md`
  - `openspec/specs/system/toon_spec.md`
- `System Soul / cross-spec governance`
  - `openspec/specs/system/system_soul_spec.md`
  - `openspec/specs/system/cross_spec_governance_spec.md`
- `Writing Knowledge Library`
  - `openspec/specs/system/writing_knowledge_library_spec.md`
  - partial code path: `backend/app/services/writing_knowledge/writing_knowledge_importer.py`
- `Pattern Miner / beat extraction / conflict stack`
  - `openspec/specs/rag/pattern_miner_spec.md`
  - `openspec/specs/rag/scene_beat_extractor_spec.md`
  - `openspec/specs/rag/conflict_pattern_detector_spec.md`
  - `openspec/specs/rag/conflict_ruleset_spec.md`
  - `openspec/specs/rag/conflict_to_template_ranking_spec.md`
- `Template lifecycle and builder v2`
  - `openspec/specs/rag/template_library_spec.md`
  - `openspec/specs/rag/template_library_builder_v2_spec.md`
  - `openspec/specs/rag/template_lifecycle_spec.md`
- `Evaluator deepening`
  - `openspec/specs/eval/pattern_fit_scorer_spec.md`
  - `openspec/specs/eval/revision_advisor_spec.md`
  - `openspec/specs/eval/scene_quality_predictor_spec.md`
- `Worldbook long-tail`
  - `openspec/specs/worldbook/worldbook_provenance_tracking_spec.md`
  - `openspec/specs/worldbook/universe_pack_data_flow_spec.md`
  - `openspec/specs/worldbook/universe_pack_format_spec.md`
  - partial code path: `backend/app/services/worldbook/universe_pack_loader.py`
- `DBQA expansion`
  - `openspec/specs/qa/dbqa_pipeline_integration_spec.md`
  - `openspec/specs/qa/multi_db_health_matrix_spec.md`
- `Workflow memory/history`
  - `openspec/specs/workflow/scenario_history_spec.md`
  - `openspec/specs/workflow/scenario_history_ssot_spec.md`

### How to interpret them
- `implemented`: there is code, route/service/tests, and it materially participates in runtime
- `building`: there is code/spec/test shape, but it is not yet a clean surfaced module or full runtime chain
- `planned/spec-led`: there is strong spec intent, but runtime promotion is not yet done

## 6. Current State by Category

### Completed or stably surfaced
- WritingDesk
- Orchestrator
- PromptEngine
- StoryEngine
- Worldbook
- Character
- DBQA runtime health matrix
- Token Meter / Dashboard
- Resource Planner / ResourceBinder
- Model Council
- Chat Assistant
- DramaticGraph / PlotGraph
- RAG Debug / Story Debug surfaces

### Building or partially proven
- Data Ingest `novel_decomp` end-to-end runtime chain
- Template as first-class runtime layer
- Evaluator deepening beyond current surfaced slice
- Governance & Multi-Chat as true runtime surface
- Inspiration Hub
- Creative Graph
- Context packet / engineering context endpoint
- Rewrite Assistant
- Voice intent / voice panel
- Story Graph
- JSON->TOON generalized pipeline

### Planned / spec-led
- Pattern Miner / Scene Beat Extractor / Conflict stack
- Revision Advisor / Pattern Fit scorer full runtimeization
- Writing Knowledge Library full integration
- Worldbook provenance + universe pack full promotion
- Multi-DB health matrix broader rollout
- Scenario history / workflow memory chain

### Legacy or non-authoritative
- `docs/module_maps/*`
- `docs/taskmaps/taskmap_openclaw_novel_system_v2.*`
- `/Users/dylanyeh/bin/oc_dispatch_codex_job_v4.sh` as primary Novel System runtime path
- `plane_import/audit/v3/*` as architecture reading layer

## 7. What Steady-State Development Should Look Like

Steady-state development after convergence should not mean "more authority versions." It should mean:

1. Read architecture from main repo docs and locator, not from audit bundles.
2. Develop by module/product track, not by family name.
3. Use PromptEngine + runtime prompt locator as the canonical answer for prompt ownership.
4. Treat `ns.data_ingest:novel_decomp` as a real, named runtime gap until chain proof exists.
5. Keep DBQA on product iteration, not on authority inflation.
6. Promote planned/spec-led domains only when they gain executable runtime truth.

## 8. What You Should Expect to See When This Architecture Is Healthy

When the system is healthy, you should be able to answer these without opening `plane_import`:

- Where is the code for a module?
- Which prompts shape outline generation?
- Which prompts shape main prose generation?
- Which hotcore blocks are influencing revision and structure?
- Which capabilities are product features vs. spec-only ideas?
- Which tracks are done, building, or intentionally held?

If you still need family memory to answer those, the architecture is still drifting.
