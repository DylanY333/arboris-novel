# Pattern Fit Scorer Specification v1 (NS-EVAL-002)

## 1. Purpose
- Provide the second-layer evaluator that scores how well a chapter/scene matches a selected template (TOON + CE), focusing on structural alignment and narrative intent fit rather than raw quality.
- Supply reusable fit signals (subscores, alignment maps, rationales) that flow into Template Layer quality scoring, StoryEngine payload v3 (`evaluator_context`), and rerank loops.

## 2. Positioning and Inputs
- Pipeline position: runs after Template selection/StoryEngine payload assembly and after NS-EVAL-001 scene-level scoring (when available), before Template quality_score updates or rerank.
- Required inputs: `template_context` (TOON schema: scene_type, beats[], emotional_valence, pattern_features[], source_refs, quality_score), CE high-signal summary + pattern_features for the evaluated chapter/scene, and the chapter text or scene chunk being scored.
- Optional inputs: Scene Evaluator outputs for the same text, used only as secondary signals (no hard dependency); orchestrator trace for trigger_reason.
- Degraded mode: if TOON or CE pattern_features are missing/stale, scoring continues with explicit penalties and a recorded `mode=degraded`.

## 3. Scoring Dimensions (Spec-only)
- structural_similarity: beat-level alignment between chapter TOON view and template beats/emotional_valence, rewarding ordered coverage and penalizing missing or reordered beats beyond tolerance.
- pattern_feature_overlap: coverage of template pattern_features within CE-extracted features of the chapter, weighting CE-designated critical features higher.
- semantic_overlap: intent/tonal/setting overlap between chapter text (or beat rationales) and template intent/scene_type, computed via rule-based checks plus embedding/LLM similarity (model-agnostic).
- penalties: missing required inputs, unresolved source_refs, or conflicting scene_type reduce the final score but are transparent in outputs.

## 4. Outputs
- Primary: `pattern_fit_score` (0–100), with sub-scores for structural_similarity, pattern_feature_overlap, semantic_overlap.
- Secondary: `beat_alignment_map` (template beat → chapter span/beat_id with match quality), `feature_coverage` (per pattern_feature coverage + rationale), `mode` (full/degraded), and warning flags.
- Glue: outputs MUST be persisted in StoryEngine `evaluator_context` and Template Layer quality_score update hooks, preserving template_id/source_refs and CE/TOON references.

## ADDED Requirements
### Requirement: PatternFit-Input-Integrity
The scorer MUST validate required inputs (template_context with TOON schema + CE pattern_features for the evaluated text) before scoring, mark `mode=degraded` when any required block is missing/stale, and record explicit penalties instead of silently skipping dimensions.

#### Scenario: Degraded mode with missing TOON
- **WHEN** a chapter is scored but the template_context lacks TOON beats/emotional_valence
- **THEN** the scorer SHALL still run, set `mode=degraded`, apply the defined structural penalty, and include a warning that structural_similarity is approximate due to missing TOON guidance

### Requirement: PatternFit-Partial-Beats-Usage
The scorer MUST consult `template.metadata.partial_beats` in template_context: metadata.partial_beats=true SHALL mark structural_similarity as degraded, apply a partial-beats penalty or lower weight, and note regeneration risk; metadata.partial_beats=false SHALL keep full-weight structural alignment with no penalty.

#### Scenario: Partial beats trigger degraded structural alignment
- **GIVEN** template_context includes metadata.partial_beats=true
- **WHEN** the scorer computes structural_similarity and penalties
- **THEN** it SHALL reduce reliance on missing beats (or apply the partial-beats penalty), flag mode degradation in outputs, and only use full-weight alignment when metadata.partial_beats=false

### Requirement: PatternFit-Structural-Similarity
The scorer MUST compute structural_similarity by aligning chapter beats (or CE-derived beat spans) to template beats/emotional_valence, measuring ordered coverage, allowable drift (e.g., ±1 position tolerance), and missing/extra beats; it SHALL expose the alignment decisions via `beat_alignment_map`.

#### Scenario: Beat coverage with drift tolerance
- **WHEN** the chapter provides beat spans that map to all template beats within ±1 position and match emotional_valence direction
- **THEN** structural_similarity SHALL be ≥0.8 (on 0–1 scale), and the beat_alignment_map SHALL show ordered matches with drift noted but not penalized beyond the tolerance

### Requirement: PatternFit-Pattern-Feature-Overlap
The scorer MUST calculate pattern_feature_overlap as weighted coverage of template pattern_features found in CE features for the chapter, treating CE-marked critical features as 2× weight, and documenting which features are missing or substituted.

#### Scenario: Critical features boost coverage
- **WHEN** all critical template pattern_features are present in the chapter CE features and ≥70% of non-critical features match
- **THEN** pattern_feature_overlap SHALL be ≥0.85, and feature_coverage SHALL list matched, missing, and substituted features with weights applied

### Requirement: PatternFit-Semantic-Overlap
The scorer MUST assess semantic_overlap between the chapter text (or beat rationales) and template intent/scene_type using (a) rule checks for scene_type consistency and forbidden mismatches, and (b) embedding/LLM similarity of beat intent/outcome pairs, combining them into a 0–1 subscore.

#### Scenario: Semantic alignment confirmed
- **WHEN** the chapter’s beat intents match the template scene_type and achieve high embedding/LLM similarity to template beat intents
- **THEN** semantic_overlap SHALL be ≥0.8, and the scorer SHALL note both rule and model evidence in the rationale

### Requirement: PatternFit-Weighted-Score
The final pattern_fit_score MUST be computed as: `100 * (0.40 * structural_similarity + 0.35 * pattern_feature_overlap + 0.25 * semantic_overlap) - penalties`, clamped to [0, 100]; penalties SHALL include at least: missing TOON (-15), missing CE pattern_features (-10), scene_type conflict (-20), and unresolved source_refs (-5).

#### Scenario: Score composed with penalties
- **WHEN** structural_similarity=0.9, pattern_feature_overlap=0.8, semantic_overlap=0.75, and no penalties apply
- **THEN** the pattern_fit_score SHALL be computed as 100 * (0.40*0.9 + 0.35*0.8 + 0.25*0.75) = 82.5, recorded in evaluator_context with the component subscores

### Requirement: PatternFit-Context-Export
The scorer MUST export subscores, pattern_fit_score, beat_alignment_map, feature_coverage, mode, and penalties into StoryEngine `evaluator_context` and Template Layer quality_score hooks, keyed by template_id/source_refs and chapter/scene identifiers, to enable rerank/QA reuse.

#### Scenario: Fit signals persisted for rerank
- **WHEN** a pattern fit evaluation completes
- **THEN** the scorer SHALL write the scores and alignment artifacts into evaluator_context (and any Template quality_score update payload), preserving template_id/source_refs and CE/TOON references so Orchestrator or QA can rerank or audit without recomputation
