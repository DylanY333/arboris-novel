# Author Scenario Flow Specification v1

## 1. Purpose
- Define how WritingDesk surfaces scenario templates, material packs, CE pattern features, and orchestrates StoryEngine Payload v3 for authoring tasks.
- Establish the handoff between WritingDesk UI/UX, Orchestrator v1 (NS-RAG-013), Template Layer (TOON), CE signals, and StoryEngine (payload v3; foundation for NS-WF-002/003).

## 2. UI/UX Behavior (WritingDesk)
- Scene type display: WritingDesk SHALL show the `scene_type` selected for the scenario using the controlled vocabulary from Template Library/TOON, with inline definition/intent and warning states if the outline intent and template scene_type diverge.
- Template layer rendering: The UI SHALL render beats as an ordered list/timeline plus an emotional valence curve, preserving TOON order; pattern_features from CE must be overlaid on beats; quality/state from template_context (e.g., pending/approved) is visible.
- Material pack (groups) display: Orchestrator-supplied groups (characters, conflicts, lore, references, prior chapters) SHALL be shown as grouped cards/lists with counts and freshness indicators, and each group item SHALL expose source_refs for traceability.
- CE pattern feature display: CE-derived pattern_features (hook, reveal, reversal, pacing, conflict checkpoints, etc.) SHALL be presented as tags with tooltips describing their narrative function and, when available, anchored to the beats they decorate.

## 3. Data Flow (WritingDesk → Orchestrator → StoryEngine)
- WritingDesk emits the author’s intent (selected outline node/scene, desired scene_type, optional filters) to Orchestrator v1.
- Orchestrator queries Template Library by scene_type (+pattern_features filters) and returns `template_context` (TOON beats, emotional_valence, pattern_features, source_refs, quality_score) plus CE bundles (pattern_features, condensed summaries) and grouped materials.
- WritingDesk renders the returned template view, groups, and CE tags; author may accept/pin selections or request refresh/rerank.
- On commit, Orchestrator assembles `payload_v3` for StoryEngine with:
  - `scene_type` and `template_context` (from Template Library/TOON)
  - `material_groups` mapped into a `scenario_context` block with source_refs
  - CE-compressed `merged_context` (characters → world rules → RAG summaries → CITAF cues) per context_engineering_spec
  - `pattern_features` surfaced both at top-level and per-beat for template alignment
  - `evaluator_context` reserved for NS-EVAL/scene_evaluator_spec interoperability
- StoryEngine consumes payload_v3, generates or revises the scene, and emits outputs (story text, TOON-aligned view, evaluator_context) that WritingDesk can render or loop back for retries.

## ADDED Requirements

### Requirement: Scene-Type-Display
WritingDesk MUST display the scenario’s `scene_type` using the controlled vocabulary from Template Library/TOON, highlight its narrative intent, and flag divergence if the outline intent conflicts with the chosen scene_type.

#### Scenario: Scene type visible with intent guardrail
- **WHEN** an author opens a scene in WritingDesk
- **THEN** the UI SHALL show the selected `scene_type` label with its intent/definition, and if the outline intent differs, present a warning while keeping the template selection usable

### Requirement: Template-Beats-Valence-UX
WritingDesk MUST render the selected template’s beats in order with an emotional valence curve and overlay CE pattern_features per beat, preserving TOON structure and template_context quality state.

#### Scenario: Template timeline rendered before generation
- **WHEN** Orchestrator returns a template_context
- **THEN** WritingDesk SHALL show an ordered beats timeline plus valence curve, annotate beats with pattern_features and quality state, and keep template_id/source_refs visible before the author triggers generation

### Requirement: Material-Group-Display
WritingDesk MUST show Orchestrator-provided material groups (characters, conflicts, lore, references, prior chapters) with counts, freshness/status, and source_refs so authors can audit what will enter payload_v3.

#### Scenario: Groups previewed with traceability
- **WHEN** Orchestrator returns grouped materials for a scene
- **THEN** WritingDesk SHALL list each group with item counts and freshness, allow expansion to view items, and show source_refs for every item before commit

### Requirement: CE-Pattern-Feature-Visibility
WritingDesk MUST expose CE pattern_features as tags with tooltips describing narrative function and, when possible, anchor them to beats so authors see how CE signals guide generation.

#### Scenario: CE tags mapped to beats
- **WHEN** CE provides pattern_features for the current scene/template
- **THEN** WritingDesk SHALL render them as tags, show descriptions on hover, and display beat anchors (e.g., hook on beat 1, reversal on beat 5)

### Requirement: PayloadV3-Assembly
Orchestrator MUST assemble payload_v3 for StoryEngine by injecting template_context (TOON-aligned), CE-compressed merged_context, pattern_features, evaluator_context reservation, and material_groups mapped to scenario_context, in line with NS-WF-002 (Auto-RAG-in-SE) and NS-WF-003 (payload v3).

#### Scenario: Payload v3 emitted on author commit
- **WHEN** an author confirms generation in WritingDesk
- **THEN** Orchestrator SHALL build payload_v3 with scene_type, template_context (beats/emotional_valence/pattern_features/source_refs/quality_score), CE merged_context ordering, material_groups as scenario_context with source_refs, and reserve evaluator_context, before invoking StoryEngine
