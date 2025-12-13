## ADDED Requirements
### Requirement: Author-Orchestrator-V2-Template-Aware
Author Orchestrator v2 SHALL accept scene_type plus CE/TOON-derived pattern_features/metadata, query Template Library by scene_type, perform hybrid retrieval, and return a material pack that includes `template_context` (template_id, scene_type, beats[], emotional_valence, pattern_features[], source_refs[], quality_score) alongside chunk hits annotated with selection_reason and CE features.

#### Scenario: Template and hits returned together
- **WHEN** a scene request provides scene_type with optional CE pattern_features and metadata
- **THEN** the orchestrator SHALL fetch templates by scene_type, select/return a template_context with beats/valence/features/source_refs/quality_score, run hybrid search, and respond with the template plus ranked hits (with scores/source_refs) so StoryEngine can consume both in one call
