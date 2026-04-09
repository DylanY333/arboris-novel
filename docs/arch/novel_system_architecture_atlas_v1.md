# Novel System Architecture Atlas v1

Current Gate: `PASS`

See also:
- `docs/arch/novel_system_full_landscape_blueprint_v1.md`
- `docs/ssot/novel_system_capability_landscape_v1.json`

This atlas is the main-repo navigation layer. It replaces evidence-first reading and points readers to code, prompts, UI/API surfaces, tests, and known gaps.

## Runtime Spine
### WritingDesk
- owner_module: `ns.writingdesk`
- entrypoint_files: `frontend/src/views/WritingDesk.vue`, `backend/app/api/writingdesk_snapshot_api_v1.py`, `backend/app/api/routers/openclaw_assistant.py`
- input_artifacts: Author scene intent, Snapshot index request, OpenClaw assistant request
- output_artifacts: AuthorSceneRequest, WritingDesk snapshot payload, Assistant plan request
- downstream_stage: `Orchestrator`
- known_gaps: none

### Orchestrator
- owner_module: `ns.orchestrator`
- entrypoint_files: `frontend/src/api/orchestrator.ts`, `backend/app/api/routers/orchestrator.py`, `backend/app/services/orchestrator_service.py`
- input_artifacts: AuthorSceneRequest, Prompt blueprint refs, RAG context
- output_artifacts: Orchestrator run plan, Prompt selection context, StoryEngine payload request
- downstream_stage: `PromptEngine`
- known_gaps: none

### PromptEngine
- owner_module: `ns.prompt_engine`
- entrypoint_files: `backend/app/data/prompt_blueprints.py`, `backend/app/services/prompt_service.py`, `backend/app/services/prompt_engine/prompt_orchestrator_hotcore_v1.py`
- input_artifacts: Prompt blueprint ids, Hotcore block refs, Prompt ownership metadata
- output_artifacts: Resolved runtime prompt set, Rendered prompt blocks
- downstream_stage: `StoryEngine`
- known_gaps: none

### StoryEngine
- owner_module: `ns.story_engine`
- entrypoint_files: `backend/app/api/routers/story_engine.py`, `backend/app/services/story_engine_service.py`, `backend/app/services/story_engine/prompt_orchestrator.py`
- input_artifacts: StoryEngine payload request, Resolved prompt set, Worldbook / character context
- output_artifacts: Scene/chapter draft, Story debug context, Evaluator input payload
- downstream_stage: `Evaluator`
- known_gaps: none

### Evaluator
- owner_module: `ns.evaluator`
- entrypoint_files: `backend/app/services/evaluation_service.py`, `backend/app/services/evaluator/scene_evaluator_v1.py`, `backend/app/services/evaluator/scene_quality_predictor_v1.py`
- input_artifacts: Scene/chapter draft, Evaluation prompt, Context signals
- output_artifacts: Evaluator score bundle, Revision hints, Preview diagnostics
- downstream_stage: `Revision/feedback`
- known_gaps: Pattern Fit scorer and Revision Advisor remain only partially surfaced.

### Revision/feedback
- owner_module: `ns.writingdesk`
- entrypoint_files: `frontend/src/views/WritingDesk.vue`, `backend/app/api/routers/openclaw_assistant.py`, `backend/app/services/openclaw_assistant_service.py`
- input_artifacts: Evaluator score bundle, Revision hints, OpenClaw assistant plan
- output_artifacts: Next author action, Prompt block inspection, Follow-up write request
- downstream_stage: `WritingDesk`
- known_gaps: none

## Surfaced Modules
### Data Ingest (`ns.data_ingest`)
- runtime_tier: `runtime_support`
- runtime_truth_status: `partial`
- bounded_context: `data_knowledge`
- entrypoint_files: `backend/app/api/routers/import_and_extraction.py`, `backend/app/api/routers/rag_engine.py:ingest_rag`, `backend/app/api/routers/writer.py:ingest_chapter`, `backend/app/services/chapter_ingest_service.py:ChapterIngestionService`, `backend/app/services/ingest/decomp_to_rag_adapter.py`, `backend/app/services/ingest/novel_decomp_engine.py:decompose_novel`, `backend/app/services/ingest_pipeline.py:IngestPipeline`, `backend/prompts/character_extraction.md`, `backend/prompts/extraction.md`, `frontend/src/views/KnowledgeInboxView.vue`, `frontend/src/views/NovelImport.vue`, `frontend/src/views/RAGIngestionView.vue`
- canonical_runtime_files: `backend/app/api/routers/import_and_extraction.py`, `backend/app/repositories/worldbook_repository.py`, `backend/app/services/chapter_ingest_service.py`, `backend/app/services/ingest/decomp_to_rag_adapter.py`, `backend/app/services/ingest/novel_decomp_engine.py`, `backend/app/services/ingest_pipeline.py`, `backend/app/services/rag/asr_validator_v1.py`, `backend/app/services/rag/material_grouping_service.py`, `backend/app/services/rag/query_planner_service.py`, `frontend/src/views/KnowledgeInboxView.vue`, `frontend/src/views/NovelImport.vue`, `frontend/src/views/RAGIngestionView.vue`
- prompt_ownership: explicit_assets
- ui_surfaces: `frontend/src/views/KnowledgeInboxView.vue`, `frontend/src/views/NovelImport.vue`, `frontend/src/views/RAGIngestionView.vue`
- api_surfaces: `backend/app/api/routers/import_and_extraction.py`, `backend/app/api/routers/rag_engine.py`, `backend/app/api/routers/writer.py`
- tests: `backend/tests/services/ingest/test_decomp_to_rag_adapter.py`, `backend/tests/services/rag/test_asr_validator_v1.py`, `backend/tests/services/rag/test_query_planner_service.py`, `backend/tests/test_ingest_scripts.py`, `backend/tests/test_material_grouping_service.py`, `backend/tests/test_novel_decomp_engine.py`
- docker_runtime_roots: `/app/prompts`
- known_gaps: Novel Decomp is now navigable inside the main repo, but import/API chain proof remains incomplete and stays a runtime blocking gap until end-to-end ingest evidence exists.

### Template (`ns.template`)
- runtime_tier: `runtime_support`
- runtime_truth_status: `partial`
- bounded_context: `composition_engine`
- entrypoint_files: `backend/app/services/rag/template_builder_v2.py`, `backend/app/services/rag/template_lifecycle_engine.py`, `backend/app/services/rag/template_ranking_service.py`, `backend/app/services/rag/template_registry.py`
- canonical_runtime_files: `backend/app/services/rag/template_builder_v2.py`, `backend/app/services/rag/template_lifecycle_engine.py`, `backend/app/services/rag/template_ranking_service.py`, `backend/app/services/rag/template_registry.py`
- prompt_ownership: explicit_none
- ui_surfaces: none
- api_surfaces: none
- tests: `backend/tests/services/rag/test_template_lifecycle_engine.py`, `backend/tests/services/test_template_ranking_service.py`, `backend/tests/test_template_registry.py`, `tests/rag/test_template_builder_v2.py`
- docker_runtime_roots: none
- known_gaps: Template layer still reaches runtime primarily through Orchestrator and StoryEngine rather than its own first-class process entrypoint.

### Orchestrator (`ns.orchestrator`)
- runtime_tier: `runtime_core`
- runtime_truth_status: `proven`
- bounded_context: `composition_engine`
- entrypoint_files: `backend/app/api/routers/orchestrator.py:run_orchestrator`, `backend/app/services/orchestrator_service.py:OrchestratorService.run_chapter`, `backend/prompts/writing.md`, `frontend/src/api/orchestrator.ts:OrchestratorAPI.run`, `frontend/src/stores/orchestrator.ts:useOrchestratorStore.run`
- canonical_runtime_files: `backend/app/api/routers/orchestrator.py`, `backend/app/services/orchestrator_service.py`, `backend/app/services/rag/asr_validator_v1.py`, `backend/app/services/rag/material_grouping_service.py`, `backend/app/services/rag/orchestrator_trace_builder.py`, `backend/app/services/rag/orchestrator_v3_service.py`, `backend/app/services/rag/query_planner_service.py`, `frontend/src/api/orchestrator.ts`, `frontend/src/stores/orchestrator.ts`
- prompt_ownership: explicit_assets
- ui_surfaces: `backend/app/api/routers/orchestrator.py`, `frontend/src/api/orchestrator.ts`, `frontend/src/stores/orchestrator.ts`
- api_surfaces: `backend/app/api/routers/orchestrator.py`
- tests: `backend/tests/services/rag/test_asr_validator_v1.py`, `backend/tests/services/rag/test_orchestrator_trace_builder.py`, `backend/tests/services/rag/test_query_planner_service.py`, `backend/tests/services/test_author_orchestrator_v2.py`, `backend/tests/services/test_author_orchestrator_v3.py`, `backend/tests/test_material_grouping_service.py`, `backend/tests/test_orchestrator_service.py`
- docker_runtime_roots: `/app/prompts`
- known_gaps: none

### StoryEngine (`ns.story_engine`)
- runtime_tier: `runtime_core`
- runtime_truth_status: `proven`
- bounded_context: `composition_engine`
- entrypoint_files: `backend/app/api/routers/story_engine.py`, `backend/app/services/story_engine/prompt_orchestrator.py`, `backend/app/services/story_engine_service.py:StoryEngineService.generate`
- canonical_runtime_files: `backend/app/api/routers/story_debug.py`, `backend/app/api/routers/story_engine.py`, `backend/app/services/story_engine/context_inspector_service.py`, `backend/app/services/story_engine/context_merge_service.py`, `backend/app/services/story_engine/payload_builder.py`, `backend/app/services/story_engine/prompt_orchestrator.py`, `backend/app/services/story_engine/story_auto_rag_service.py`, `backend/app/services/story_engine_service.py`, `backend/app/services/story_rag_service.py`
- prompt_ownership: explicit_assets
- ui_surfaces: `backend/app/api/routers/story_debug.py`, `backend/app/api/routers/story_engine.py`
- api_surfaces: `backend/app/api/routers/story_debug.py`, `backend/app/api/routers/story_engine.py`
- tests: `backend/tests/story_engine/test_context_merge_service.py`, `backend/tests/story_engine/test_payload_builder.py`, `backend/tests/story_engine/test_story_auto_rag_service.py`, `backend/tests/story_engine/test_story_engine_service_pipeline.py`, `backend/tests/test_story_debug_glue.py`
- docker_runtime_roots: `/app/prompts`
- known_gaps: none

### Evaluator (`ns.evaluator`)
- runtime_tier: `runtime_support`
- runtime_truth_status: `partial`
- bounded_context: `composition_engine`
- entrypoint_files: `backend/app/services/evaluation_service.py`, `backend/app/services/evaluator/rag_setting_evaluator_v1.py`, `backend/app/services/evaluator/scene_evaluator_v1.py`, `backend/app/services/evaluator/scene_quality_predictor_v1.py`
- canonical_runtime_files: `backend/app/services/evaluation_service.py`, `backend/app/services/evaluator/rag_setting_evaluator_v1.py`, `backend/app/services/evaluator/scene_evaluator_v1.py`, `backend/app/services/evaluator/scene_quality_predictor_v1.py`
- prompt_ownership: explicit_assets
- ui_surfaces: none
- api_surfaces: none
- tests: `backend/tests/evaluator/test_rag_setting_evaluator_v1.py`, `backend/tests/evaluator/test_scene_quality_predictor_v1.py`, `backend/tests/services/evaluator/test_scene_evaluator_v1.py`, `backend/tests/test_evaluation_service.py`
- docker_runtime_roots: `/app/prompts`
- known_gaps: Pattern Fit scorer and Revision Advisor remain partially surfaced at the implementation boundary.

### PromptEngine (`ns.prompt_engine`)
- runtime_tier: `runtime_core`
- runtime_truth_status: `proven`
- bounded_context: `composition_engine`
- entrypoint_files: `backend/app/api/routers/prompt_engine.py`, `backend/app/services/prompt_service.py`, `backend/prompts/writing.md`, `frontend/src/api/promptModules.ts`, `frontend/src/stores/promptModules.ts`, `frontend/src/views/PromptLibraryView.vue`, `knowledge_hot_core/knowledge_index.json`
- canonical_runtime_files: `backend/app/api/routers/prompt_engine.py`, `backend/app/data/prompt_blueprints.py`, `backend/app/services/prompt_engine/e2e_full_loop_v1.py`, `backend/app/services/prompt_engine/e2e_render_snapshot_v1.py`, `backend/app/services/prompt_engine/full_loop_v1.py`, `backend/app/services/prompt_engine/prompt_orchestrator_hotcore_v1.py`, `backend/app/services/prompt_engine/snapshot_index_writer_v1.py`, `backend/app/services/prompt_service.py`, `backend/prompts/`, `backend/prompts/writing.md`, `frontend/src/api/promptModules.ts`, `frontend/src/stores/promptModules.ts`, `frontend/src/views/PromptLibraryView.vue`, `knowledge_hot_core/`, `knowledge_hot_core/knowledge_index.json`
- prompt_ownership: explicit_assets
- ui_surfaces: `backend/app/api/routers/prompt_engine.py`, `frontend/src/api/promptModules.ts`, `frontend/src/stores/promptModules.ts`, `frontend/src/views/PromptLibraryView.vue`
- api_surfaces: `backend/app/api/routers/prompt_engine.py`
- tests: `backend/tests/prompt_engine/test_e2e_full_loop_v1.py`, `backend/tests/prompt_engine/test_e2e_render_snapshot_v1.py`, `backend/tests/prompt_engine/test_full_loop_v1.py`, `backend/tests/prompt_engine/test_prompt_orchestrator_hotcore_v1.py`, `backend/tests/prompt_engine/test_snapshot_index_writer_v1.py`, `backend/tests/test_prompt_service.py`
- docker_runtime_roots: `/app/prompts`, `/app/knowledge_hot_core`
- known_gaps: none

### Character (`ns.character`)
- runtime_tier: `runtime_support`
- runtime_truth_status: `proven`
- bounded_context: `data_knowledge`
- entrypoint_files: `backend/app/api/routers/character.py`, `backend/app/api/routers/character_citaf.py`, `backend/app/api/routers/characters.py`, `backend/app/services/character_service.py`, `backend/app/services/citaf_analyzer_service.py`, `backend/prompts/character_extraction.md`, `frontend/src/views/characters/CharacterAnalyzerView.vue`, `frontend/src/views/characters/CharacterCenterView.vue`
- canonical_runtime_files: `backend/app/api/routers/character.py`, `backend/app/api/routers/character_citaf.py`, `backend/app/api/routers/characters.py`, `backend/app/services/character_service.py`, `backend/app/services/citaf_analyzer_service.py`, `frontend/src/api/character.ts`, `frontend/src/api/characters.ts`, `frontend/src/stores/characterCitaf.ts`, `frontend/src/stores/characterProfiles.ts`, `frontend/src/views/characters/CharacterAnalyzerView.vue`, `frontend/src/views/characters/CharacterCenterView.vue`
- prompt_ownership: explicit_assets
- ui_surfaces: `frontend/src/stores/characterCitaf.ts`, `frontend/src/stores/characterProfiles.ts`, `frontend/src/views/characters/CharacterAnalyzerView.vue`, `frontend/src/views/characters/CharacterCenterView.vue`
- api_surfaces: `backend/app/api/routers/character.py`, `backend/app/api/routers/character_citaf.py`, `backend/app/api/routers/characters.py`, `frontend/src/api/character.ts`, `frontend/src/api/characters.ts`
- tests: `backend/tests/api/test_character_citaf.py`, `backend/tests/api/test_character_context.py`, `backend/tests/api/test_character_patch_api.py`, `backend/tests/test_rag_character_metadata.py`
- docker_runtime_roots: `/app/prompts`
- known_gaps: none

### Worldbook (`ns.worldbook`)
- runtime_tier: `runtime_support`
- runtime_truth_status: `proven`
- bounded_context: `data_knowledge`
- entrypoint_files: `backend/app/api/routers/worldbook.py`, `backend/app/services/worldbook_service.py`, `frontend/src/stores/worldbook.ts`
- canonical_runtime_files: `backend/app/api/routers/worldbook.py`, `backend/app/api/routers/worldbook_engine.py`, `backend/app/repositories/worldbook_repository.py`, `backend/app/services/worldbook_service.py`, `frontend/src/components/novel-detail/WorldSettingSection.vue`, `frontend/src/stores/worldbook.ts`
- prompt_ownership: explicit_none
- ui_surfaces: `backend/app/api/routers/worldbook.py`, `backend/app/api/routers/worldbook_engine.py`, `frontend/src/components/novel-detail/WorldSettingSection.vue`, `frontend/src/stores/worldbook.ts`
- api_surfaces: `backend/app/api/routers/worldbook.py`, `backend/app/api/routers/worldbook_engine.py`
- tests: `backend/tests/test_worldbook_consistency_checker.py`, `backend/tests/test_worldbook_service.py`
- docker_runtime_roots: none
- known_gaps: none

### Debug & Observability (`ns.debug_observability`)
- runtime_tier: `debug_surface`
- runtime_truth_status: `proven`
- bounded_context: `governance_release_truth`
- entrypoint_files: `backend/app/api/routers/rag_debug.py`, `backend/app/api/routers/story_debug.py`, `backend/app/services/rag/rag_debug_service.py`, `backend/app/services/rag/trace_debug_v3.py`, `backend/app/services/story_engine/story_debug_glue.py`
- canonical_runtime_files: `backend/app/api/routers/rag_debug.py`, `backend/app/api/routers/story_debug.py`, `backend/app/services/rag/rag_debug_service.py`, `backend/app/services/rag/trace_debug_v3.py`, `backend/app/services/story_engine/story_debug_glue.py`
- prompt_ownership: explicit_none
- ui_surfaces: none
- api_surfaces: `backend/app/api/routers/rag_debug.py`, `backend/app/api/routers/story_debug.py`
- tests: `backend/tests/test_rag_search_debug.py`, `backend/tests/test_story_debug_glue.py`, `backend/tests/test_trace_debug_v3.py`
- docker_runtime_roots: none
- known_gaps: none

### DBQA (`ns.dbqa`)
- runtime_tier: `runtime_support`
- runtime_truth_status: `proven`
- bounded_context: `platform_runtime`
- entrypoint_files: `backend/app/api/routers/dbqa.py:get_dbqa_health_matrix`, `backend/app/services/dbqa_runtime_service.py:DBQARuntimeService.get_health_matrix`
- canonical_runtime_files: `backend/app/api/routers/__init__.py`, `backend/app/api/routers/dbqa.py`, `backend/app/schemas/dbqa.py`, `backend/app/services/dbqa_runtime_service.py`, `scripts/guards/ns_eval_003_impl_v4_run_all.sh`, `scripts/guards/ns_eval_004_impl_v1_run_all.sh`
- prompt_ownership: explicit_none
- ui_surfaces: none
- api_surfaces: `backend/app/api/routers/dbqa.py`
- tests: `backend/tests/api/test_dbqa_routes.py`, `backend/tests/services/test_dbqa_runtime_service.py`, `backend/tests/test_dbqa_service.py`
- docker_runtime_roots: none
- known_gaps: DBQA now exposes a surfaced read-only runtime health matrix, but broader mutation/reconciliation workflows remain out of scope for this reassessment.

### Governance & Multi-Chat (`ns.governance_multichat`)
- runtime_tier: `runtime_support`
- runtime_truth_status: `partial`
- bounded_context: `governance_release_truth`
- entrypoint_files: `task_registry/novel_engine_registry_v1.json`, `task_registry/overall_task_map_v2.json`, `task_registry/task_map_v1.json`, `task_registry/voice_registry_v1.json`
- canonical_runtime_files: `task_registry/novel_engine_registry_v1.json`, `task_registry/overall_task_map_v2.json`, `task_registry/task_map_v1.json`, `task_registry/voice_registry_v1.json`
- prompt_ownership: explicit_none
- ui_surfaces: none
- api_surfaces: none
- tests: `tools/mswea/tests/test_mswea_factory_task_registry_sync_v1.py`
- docker_runtime_roots: none
- known_gaps: Governance and multi-chat remain registry/spec oriented and are not yet lifted into a first-class runtime entrypoint.

### WritingDesk (`ns.writingdesk`)
- runtime_tier: `authoring_surface`
- runtime_truth_status: `proven`
- bounded_context: `author_experience`
- entrypoint_files: `backend/app/api/routers/openclaw_assistant.py:build_assistant_plan`, `backend/app/api/writingdesk_snapshot_api_v1.py:get_snapshot_index`, `backend/app/services/openclaw_assistant_service.py:OpenClawAssistantService.build_response`, `backend/app/services/writingdesk/consume_snapshot_api_v1.py:get_consumed_snapshot`, `frontend/src/api/openclawAssistant.ts:buildOpenClawAssistantPlan`, `frontend/src/api/writingdeskSnapshots.ts:WritingDeskSnapshotsAPI.getIndex`, `frontend/src/components/writing-desk/WDOpenClawAssistantPanel.vue:runAssistant`, `frontend/src/views/WritingDesk.vue`, `knowledge_hot_core/knowledge_index.json`
- canonical_runtime_files: `backend/app/api/routers/openclaw_assistant.py`, `backend/app/api/writingdesk_snapshot_api_v1.py`, `backend/app/services/openclaw_assistant_service.py`, `backend/app/services/writingdesk/consume_snapshot_api_v1.py`, `backend/app/services/writingdesk/consume_snapshot_v1.py`, `backend/app/services/writingdesk/minimal_view_v1.py`, `backend/app/services/writingdesk/prompt_blocks_inspect_v1.py`, `backend/app/services/writingdesk/snapshot_viewmodel_v1.py`, `frontend/src/api/openclawAssistant.ts`, `frontend/src/api/writingdeskSnapshots.ts`, `frontend/src/components/writing-desk/WDOpenClawAssistantPanel.vue`, `frontend/src/stores/novel.ts`, `frontend/src/views/WritingDesk.vue`
- prompt_ownership: explicit_assets
- ui_surfaces: `backend/app/api/routers/openclaw_assistant.py`, `backend/app/api/writingdesk_snapshot_api_v1.py`, `frontend/src/api/openclawAssistant.ts`, `frontend/src/api/writingdeskSnapshots.ts`, `frontend/src/components/writing-desk/WDOpenClawAssistantPanel.vue`, `frontend/src/stores/novel.ts`, `frontend/src/views/WritingDesk.vue`
- api_surfaces: `backend/app/api/routers/openclaw_assistant.py`, `backend/app/api/writingdesk_snapshot_api_v1.py`
- tests: `backend/tests/api/test_openclaw_assistant_api_v1.py`, `backend/tests/openclaw/test_assistant_gateway_api_v1.py`, `backend/tests/services/test_openclaw_assistant_service_v1.py`, `backend/tests/test_openclaw_prompt_governance_v2.py`, `backend/tests/writingdesk/test_consume_snapshot_api_v1.py`, `backend/tests/writingdesk/test_consume_snapshot_v1.py`, `backend/tests/writingdesk/test_e2e_smoke_v1.py`, `backend/tests/writingdesk/test_minimal_view_v1.py`, `backend/tests/writingdesk/test_prompt_blocks_inspect_v1.py`, `backend/tests/writingdesk/test_snapshot_viewmodel_v1.py`
- docker_runtime_roots: `/app/prompts`, `/app/knowledge_hot_core`
- known_gaps: none
