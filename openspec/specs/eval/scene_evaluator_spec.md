# Scene Evaluator Specification v1

## 1. Purpose
- Establish the baseline evaluator that scores a single scene/paragraph of chapter text for narrative quality and structural soundness.
- Provide the foundational signals consumed by downstream NS-EVAL-002/003/004/005 without prescribing model architecture or prompting details.

## 2. Scoring Dimensions
- hook_strength — early intrigue and pull to keep reading.
- pacing_tightness — beat-to-beat momentum and absence of drag.
- conflict_intensity — clarity and stakes of opposing forces.
- emotional_curve — shape and progression of emotional valence.
- scene_clarity/coherence — readability, grounding, and causal clarity.

## 3. Inputs and Dependencies
- CE alignment: evaluator MUST consume Context Engineering high-signal summaries and pattern features as the authoritative basis for hook/pacing/conflict signals.
- TOON alignment: evaluator SHOULD map TOON beats and emotional_valence to the scoring dimensions; missing TOON input triggers a degraded but recorded mode.
- Text input: raw scene text (single scene or paragraph) plus any linked template references.

## 4. Outputs and Workflow Glue
- Primary outputs: per-dimension scores (0–10), rationales, and cited signals (CE/TOON features).
- Aggregation hooks: structured payload suitable for dashboards and QA harnesses.
- StoryEngine payload v3 MUST reserve `evaluator_context` to persist evaluator inputs/outputs for subsequent pipelines.

## ADDED Requirements
### Requirement: Scene-Evaluator-Signal-Inputs
The evaluator MUST ingest CE-produced high-signal summaries and pattern features as first-class inputs and treat them as the authoritative cues for hook, pacing, and conflict interpretation.

#### Scenario: CE signals drive scoring
- **WHEN** a scene is submitted for evaluation
- **THEN** the evaluator SHALL load CE high-signal summary + pattern features, map them to hook/pacing/conflict cues, and refuse scoring if CE inputs are missing, stale, or mismatched to the scene reference.

### Requirement: Scene-Evaluator-Scoring-Dimensions
The evaluator MUST emit the five baseline dimensions (hook_strength, pacing_tightness, conflict_intensity, emotional_curve, scene_clarity/coherence) with normalized 0–10 scores, short rationales, and cited evidence snippets.

#### Scenario: All dimensions returned with evidence
- **WHEN** evaluation completes
- **THEN** the response SHALL include all five scores, a one-line rationale per dimension, and evidence pointers (text spans or CE/TOON signal IDs) used to justify each score.

### Requirement: Scene-Evaluator-TOON-Alignment
The evaluator MUST align TOON beats and emotional_valence to its scoring rubrics, using beat order and valence trajectory to influence pacing_tightness, emotional_curve, and hook_strength.

#### Scenario: TOON-informed scoring path
- **WHEN** TOON payload (beats, emotional_valence, pattern_features) is provided with the scene
- **THEN** the evaluator SHALL validate schema conformity, map beats to pacing/hook checks, map emotional_valence to emotional_curve scoring, and record that TOON-informed mode was used.

### Requirement: Scene-Evaluator-Partial-Beats-Handling
The evaluator MUST read `template.metadata.partial_beats` when template/TOON context is provided; metadata.partial_beats=true SHALL trigger degraded weighting for beats-dependent dimensions (pacing_tightness, hook_strength, emotional_curve) and record the gap, while metadata.partial_beats=false keeps full TOON influence without penalty.

#### Scenario: Partial beats lower confidence but not invented
- **WHEN** the scene is evaluated with template context where metadata.partial_beats=true
- **THEN** the evaluator SHALL avoid inferring missing beats, down-weight TOON-driven checks, mark the degraded influence in rationale/evaluator_context, and only apply full beats-based scoring when metadata.partial_beats=false

### Requirement: Scene-Evaluator-Context-Export
Evaluator outputs MUST be serializable as a structured block (`scene_scores`) plus `evaluator_context` suitable for StoryEngine payload v3, preserving CE/TOON references for downstream reuse.

#### Scenario: StoryEngine payload v3 reserves evaluator_context
- **WHEN** StoryEngine assembles payload v3 for generation, review, or QA
- **THEN** it SHALL include an `evaluator_context` section containing (a) the scene text reference, (b) CE/TOON signal references, and (c) the evaluator’s per-dimension scores and rationales.

### Requirement: Scene-Evaluator-Operational-Modes
The evaluator MUST operate in two explicit modes: (1) full-context mode when CE and TOON are present; (2) degraded-text-only mode with flagged gaps, without silently interpolating missing signals.

#### Scenario: Degraded mode flagged without TOON
- **WHEN** only raw scene text and CE summary are available (TOON absent)
- **THEN** the evaluator SHALL still return all five scores, mark `mode=degraded`, note missing TOON influences in the rationale, and emit a warning flag for QA consumers.
