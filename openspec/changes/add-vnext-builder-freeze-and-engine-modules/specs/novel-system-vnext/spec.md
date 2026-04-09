## ADDED Requirements
### Requirement: Canonical-Backbone-and-Extension-Modules
Novel System SHALL retain `Module 1-12` as the canonical backbone and add `Module 13-17` as the formal vNext extension layer.

#### Scenario: Builder freeze references canonical module map
- **WHEN** a Builder reads the vNext freeze source
- **THEN** the system SHALL expose a single canonical module map where `Module 1-12` remain authoritative and `Module 13-17` extend them without replacing them

### Requirement: Engine-Pack-Schema-Is-Executable
`M13` SHALL treat each engine pack as an executable artifact rather than a classification tag, and each engine pack SHALL include `engine_id`, `engine_name`, `engine_version`, `engine_family`, `compatibility_matrix`, `promotion_source`, `target_reader_effects`, `reader_effect_rubric_ref`, `activation_conditions`, `required_artifacts`, `chapter_pressure_rules`, `scene_pressure_rules`, `hook_types`, `voice_constraints_ref`, `world_coupling_requirements`, `obligation_requirements`, `forbidden_moves`, `anti_patterns`, `prompt_overlay_ref`, `eval_bundle_ref`, and `repair_playbook_ref`.

#### Scenario: Engine pack can be versioned and promoted
- **WHEN** a new novel core engine is proposed or promoted
- **THEN** the canonical engine pack SHALL record its version, compatibility, promotion source, required artifacts, and evaluation references so the Builder can reason about it without inferring hidden rules

### Requirement: Engine-Lab-Proposal-Only
`M14` SHALL be proposal-only and MAY emit `experiment_report`, `candidate_engine_delta`, `candidate_overlay_delta`, and `candidate_eval_delta`, but SHALL NOT directly overwrite canonical prompts, worldbook, character artifacts, or story artifacts.

#### Scenario: Engine lab requires governed promotion
- **WHEN** Engine Lab produces a stronger `V4` candidate
- **THEN** canonical promotion SHALL only occur through `M14 -> M6 verdict -> M5/M16 acceptance -> M11 governed writeback`

### Requirement: StoryEngine-Consumes-Approved-Assets-Only
`M4` SHALL only consume approved engine packs, approved prompt overlays, approved worldbook and character artifacts, selected branch/route artifacts, and canonical obligation artifacts.

#### Scenario: Raw notes are denied as generation input
- **WHEN** StoryEngine prepares a longform draft
- **THEN** it SHALL reject raw deconstruction notes, experiment scratchpads, Lisa transient comments, reviewer freeform notes, and external raw reference text as direct inputs

### Requirement: StoryEngine-Forbids-Analysis-Leakage
`M4` SHALL forbid analysis annotations and internal signals from entering canonical narrative output.

#### Scenario: Analysis annotation is blocked
- **WHEN** a draft payload contains `【...】` annotations, `internal_signal`, or English analyst sentences
- **THEN** StoryEngine SHALL fail the generation path rather than writing those strings into正文

### Requirement: Voice-Registry-Captures-Decision-Patterns
`M15` SHALL register both voice and action constraints for key characters, including `voice_signature`, `lexical_bias`, `forbidden_phrases`, `decision_order`, `conflict_response_order`, `forbidden_behaviors`, and `forbidden_decision_patterns`.

#### Scenario: Character action drift is detectable
- **WHEN** a protagonist reacts in a way forbidden by its registered decision pattern
- **THEN** the system SHALL treat the scene as a voice/character consistency issue rather than only a style issue

### Requirement: Dual-Evaluation-Lanes-Are-Required
The vNext system SHALL evaluate longform outputs through `M16A` Engine Regression and `M16B` Narrative QA Bench.

#### Scenario: Reader-facing quality requires both lanes
- **WHEN** a longform artifact is considered for acceptance
- **THEN** the system SHALL require both engine-specific and reader-facing evaluation lanes to pass before final acceptance

### Requirement: Narrative-UX-Truth-Uses-Cross-Surface-IDs
`M10` SHALL verify cross-surface truth using `engine_id`, `engine_version`, `selected_branch_id`, `chapter_obligation_id`, `scene_obligation_id`, `prompt_verdict_id`, and `voice_registry_version`.

#### Scenario: Dashboard and WritingDesk must align
- **WHEN** a user enters from the dashboard and continues into WritingDesk or Lisa
- **THEN** the same engine, branch, obligation, prompt verdict, and voice version identifiers SHALL be visible and consistent across UI, API, DB, and board artifacts

### Requirement: Narrative-Safety-Ingestion-Is-Stateful
`M17` SHALL track external narrative references through `raw_reference`, `licensed_reference`, `craft_vector_extracted`, `contamination_checked`, `engine_distilled`, and `canonical_safe`.

#### Scenario: Unsafe references cannot reach canonical story generation
- **WHEN** a reference has not reached `canonical_safe`
- **THEN** it SHALL be ineligible for canonical story generation or prompt writeback

### Requirement: macA-Only-Authority-Is-Fail-Closed
All product mutation, content regeneration, UI validation, Lisa validation, engine mutation, and final seal for vNext SHALL execute only on the macA canonical repo or allowed macA worktrees.

#### Scenario: Non-macA mutation is rejected
- **WHEN** a mutation is attempted from macB, a runner clone, or a non-whitelisted worktree
- **THEN** host boundary, sentinel, or import gates SHALL fail closed and block execution
