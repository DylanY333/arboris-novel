# Project Context

## Purpose
[Describe your project's purpose and goals]

## Tech Stack
- [List your primary technologies]
- [e.g., TypeScript, React, Node.js]

## Project Conventions

### Code Style
[Describe your code style preferences, formatting rules, and naming conventions]

### Architecture Patterns
[Document your architectural decisions and patterns]

### Testing Strategy
[Explain your testing approach and requirements]

### Git Workflow
[Describe your branching strategy and commit conventions]

## OpenSpec Modules

以下為本專案目前採用的 OpenSpec 模組清單（部分路徑）：

- `[NS-WB-010 Spec-only]` openspec/specs/system/world_knowledge_normalization_spec.md
- `openspec/project.md`
- `docs/governance/README.md` - Canonical governance index and rules of record
- `openspec/specs/rag/spec.md`
- `openspec/specs/rag/embedding_model_upgrade_delta.md` - NS-RAG-001 Delta: Embedding model upgrade governance
- `openspec/specs/story_engine/spec.md`
- `openspec/specs/character/spec.md`
- `openspec/specs/prompt_engine/spec.md`
- `openspec/specs/prompt_engine/prompt_orchestration_spec.md`
- `openspec/specs/qa/spec.md`
- `openspec/specs/qa/dbqa_pipeline_integration_spec.md`
- `openspec/specs/qa/db_drift_detector_spec.md` - DB Drift Detector Spec v1.1 — unified drift_report/health_matrix_report schema & severity scale
- `openspec/specs/qa/unified_coverage_gate_spec.md` - NS-QA-CORE-001 unified coverage gate; NS-QA-CORE-001-Delta-FE — Frontend Coverage Gate governance - Delta FE: frontend coverage inclusion defined (not enforced)
- `openspec/specs/system/multi_chat_spec.md`
- `openspec/specs/system/novel_decomposition_pipeline_spec.md` - Novel decomposition pipeline (raw_text→pattern_payload) spec
- `openspec/specs/ingest/ingest_engine_pattern_contract_spec.md` - Novel Decomp Engine → Pattern Payload contract (NS-INGEST-002)
- `openspec/specs/system/system_soul_spec.md` - System Soul Compliance Rules; all Specs MUST reference this compliance layer
- `openspec/specs/system/cross_spec_governance_spec.md` - CE/TOON/Soul upstream contract & cross-spec rules（Pattern/Template/Orchestrator/StoryEngine/Evaluator 唯一依據）
- `openspec/specs/system/toon_format_spec.md` - NS-SYS-902 canonical TOON Format with Cross-Spec Compliance
- `openspec/specs/rag/pattern_miner_spec.md`
- `openspec/specs/rag/scene_beat_extractor_spec.md` - v1.1 beats taxonomy frozen
- `openspec/specs/rag/conflict_pattern_detector_spec.md`
- `openspec/specs/rag/conflict_ruleset_spec.md`
- `openspec/specs/rag/conflict_to_template_ranking_spec.md`
- `openspec/specs/rag/template_library_spec.md`
- `openspec/specs/rag/template_library_builder_v2_spec.md` - NS-RAG-045 Delta: emotional_valence/template_id determinism note; v1.1 beats requirements & degradation rules
- `openspec/specs/rag/template_lifecycle_spec.md` - Template Lifecycle & Versioning Spec v1 — adds version format rules and regeneration/orchestrator integration; Delta v1.1 archived/version-format/regeneration integration
- `openspec/specs/rag/orchestrator_v3_spec.md`
- `openspec/specs/rag/orchestrator_query_planner_spec.md`
- `openspec/specs/rag/orchestrator_trace_explain_spec.md`
- `[NS-RAG-018]` openspec/specs/rag/material_grouping_spec.md - Material Grouping SSOT contract
- `openspec/specs/rag/author_scene_request_spec.md`
- `openspec/specs/story_engine/storyengine_glue_spec.md`
- `openspec/specs/story_engine/payload_versioning_spec.md` - Payload Versioning & Schema Evolution Spec v1 — governance for payload_v3 steady state and v4 planning (NS-SE-009)
- `openspec/specs/story_engine/payload_caching_reuse_spec.md` - Payload-level Caching & Reuse Spec v1 (NS-SE-010)
- `openspec/specs/character/character_patch_glue_spec.md`
- `openspec/specs/character/character_center_ui_fixes_spec.md`
- `openspec/specs/rag/template_layer_glue_spec.md`
- `openspec/specs/eval/pattern_fit_scorer_spec.md`
- `openspec/specs/eval/rag_setting_evaluator_spec.md`
- `openspec/specs/eval/revision_advisor_spec.md`
- `openspec/specs/eval/writing_knowledge_to_evaluator_signals_spec.md`
- `openspec/specs/system/writing_knowledge_library_spec.md`
- `[NS-SYS-906 Delta]` openspec/specs/system/writing_knowledge_library_spec.md - Knowledge folder layout, mapping, guardrails, normalization rules added; NS-SYS-906 Delta — Frozen KnowledgeEntry schema & canonical importer path
- `openspec/specs/system/world_knowledge_normalization_spec.md`
- `openspec/specs/worldbook/worldbook_entity_v2_spec.md`
- `openspec/specs/worldbook/worldbook_editor_v1_spec.md`
- `openspec/specs/worldbook/worldbook_patch_flow_spec.md`
- `openspec/specs/worldbook/worldbook_consistency_rules_spec.md`
- `openspec/specs/worldbook/worldbook_rag_integration_spec.md`
- `openspec/specs/worldbook/worldbook_debug_view_spec.md`
- openspec/specs/worldbook/worldbook_provenance_tracking_spec.md - Worldbook Provenance Tracking Spec v1 — 定義 WorldbookEntity v2 provenance 欄位與共用語意；v1.1 source_refs schema frozen
- `openspec/specs/worldbook/worldbook_relation_taxonomy_spec.md`
- `openspec/specs/worldbook/universe_pack_data_flow_spec.md`
- `openspec/specs/rag/ranking_surface_analyzer_spec.md`
- openspec/specs/qa/multi_db_health_matrix_spec.md - Multi-DB Health Matrix Spec v1 — 定義多 DB Provider 健康檢查矩陣與輸出格式（與 unified drift/health report schema 相容，severity scale frozen）
- openspec/specs/workflow/scenario_history_spec.md - Scenario History SSOT; read-only governance over payload_v3/orchestrator_context references

## Domain Context
[Add domain-specific knowledge that AI assistants need to understand]

## Important Constraints
[List any technical, business, or regulatory constraints]

## External Dependencies
[Document key external services, APIs, or systems]

## OpenSpec Modules
- openspec/specs/system/cross_spec_governance_spec.md - CE/TOON/Soul upstream contract & cross-spec rules
- openspec/specs/system/toon_format_spec.md - NS-SYS-902 canonical TOON Format with Cross-Spec Compliance
- openspec/specs/system/context_engineering_spec.md - Cross-Spec Compliance via cross_spec_governance_spec.md
- openspec/specs/system/toon_spec.md - Cross-Spec Compliance via cross_spec_governance_spec.md
- [NS-SYS-902 Delta] openspec/specs/system/toon_spec.md - TOON Canonical Mapping（Pattern/Template/Orchestrator 上游欄位與枚舉對齊）
- openspec/specs/system/system_soul_spec.md - Cross-Spec Compliance via cross_spec_governance_spec.md; Specs MUST declare their System Soul layer
- openspec/specs/system/architect_taskcard_precision_spec.md - Architect TaskCard precision governance spec
- openspec/specs/system/architect_eternal_rules_spec.md - Architect Eternal Rules (governance; includes Carrier/Slot Preflight)
- openspec/specs/eval/scene_evaluator_spec.md - NS-EVAL-001; Delta v1 evaluator_context canonical schema frozen in openspec/specs/eval/evaluator_v1_spec.md
- openspec/specs/eval/scene_quality_predictor_spec.md
- openspec/specs/eval/pattern_fit_scorer_spec.md
- openspec/specs/eval/rag_setting_evaluator_spec.md
- openspec/specs/eval/revision_advisor_spec.md
- openspec/specs/rag/pattern_miner_spec.md
- openspec/specs/rag/scene_beat_extractor_spec.md - v1.1 beats taxonomy frozen
- openspec/specs/rag/conflict_pattern_detector_spec.md
- openspec/specs/rag/conflict_ruleset_spec.md
- openspec/specs/rag/conflict_to_template_ranking_spec.md
- openspec/specs/rag/template_library_spec.md
- openspec/specs/rag/orchestrator_v3_spec.md
- openspec/specs/story_engine/storyengine_glue_spec.md
- openspec/specs/rag/template_layer_glue_spec.md
- openspec/specs/workflow/author_scenario_flow_spec.md
- openspec/specs/workflow/evaluator_preview_spec.md; includes Impl SSOT Freeze (paths/scope/evidence)
- openspec/specs/character/character_patch_glue_spec.md
- openspec/specs/character/character_center_ui_fixes_spec.md
- openspec/specs/system/writing_knowledge_library_spec.md
- openspec/specs/system/world_knowledge_normalization_spec.md
- openspec/specs/system/backend_test_harness_spec.md
- openspec/specs/worldbook/universe_pack_data_flow_spec.md
- openspec/specs/worldbook/universe_pack_format_spec.md - Universe Pack Format v1 standard (single/multi-world containers; Delta v1 adds world_scope naming)
