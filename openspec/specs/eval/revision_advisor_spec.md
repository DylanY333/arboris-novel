# Revision Advisor Specification v1 (NS-EVAL-005)

## 1. Purpose and Positioning
- Provide the Revision Advisor that consumes evaluator outputs (NS-EVAL-001 Scene Evaluator, NS-EVAL-002 Pattern Fit Scorer, NS-EVAL-004 Scene Quality Predictor) to generate actionable rewrite guidance across hook, pacing, conflict, emotion, and clarity.
- Act as the bridge between evaluation signals and revision plans without performing generation; outputs are structured suggestions consumable by StoryEngine payload v3 (`evaluator_context`) and tooling.

## 2. Inputs and Dependencies
- Required evaluator inputs: scene scores and rationales (hook/pacing/conflict/emotional_curve/clarity) from NS-EVAL-001; pattern_fit_score, beat_alignment_map, feature_coverage from NS-EVAL-002; quality_score + subscores from NS-EVAL-004.
- Context alignment: CE high-signal summary + pattern_features (authoritative cues) and TOON/Template context (scene_type, beats[], emotional_valence, pattern_features[], source_refs) to anchor suggestions; Template Layer Glue lineage preserved.
- Metadata: chapter/scene identifiers, span_refs, language, trigger_reason (manual vs. auto), and StoryEngine payload references (`template_context`, `toon_scene_structure`, `evaluator_context` stubs).

## 3. Outputs (Structured Suggestions)
- Primary output: `suggestions[]` of structured blocks. Each block includes: `suggestion_id`, `issue_type` (hook|pacing|conflict|emotion|clarity), `trigger_signals` (scoped to evaluator outputs + thresholds), `patch_targets` (scene_id/beat_id + CE pattern_features + template_id/source_refs), `recommended_actions` (ordered rewrite steps), `expected_effect` (score deltas or qualitative effect), `priority` (P0–P2), `confidence`, `guardrails/risks`, `dependencies` (other suggestions or missing context), and `mode` (full/degraded based on input completeness).
- Secondary outputs: `summary_plan` (ordered list of suggestion_ids with sequencing notes), `warnings` (e.g., missing CE/TOON linkage), and `consumption_notes` for StoryEngine (`apply_mode`, `human_review_required`).

## 4. How-to-Fix Rules (Spec-only)
- Hook: If hook_strength < threshold or quality_score hook subscore low, propose opening tension, stakes preview, or curiosity gaps tied to TOON beat 1 and CE hook signals; forbid template scene_type conflicts.
- Pacing: If pacing_tightness low or beat drift detected (alignment map gaps), recommend trimming filler spans, merging beats, or reordering to match TOON order within allowed drift; preserve critical CE pattern_features.
- Conflict: If conflict_intensity low or template pattern_features missing, suggest introducing or escalating opposing force aligned to template conflict beats, reinstating missing CE conflict markers.
- Emotion: If emotional_curve flat or inverted vs. TOON valence, insert or amplify emotional turns at specific beats, align affect words/imagery to CE/TOON valence trajectory.
- Clarity: If scene_clarity/coherence low or semantic_overlap penalties exist, call for grounding (who/where/why) and causal linkage fixes, with concrete span targets and entity references from CE summary.

## Builder Summary
- Ingest evaluator outputs + CE/TOON/template context, validate freshness, and set mode (full/degraded).
- Map evaluator signals to issue types and apply rule-based fixes to generate structured suggestion blocks with patch_targets and recommended_actions.
- Rank and package suggestions into a summary plan, preserving Template Layer lineage and StoryEngine payload v3 compatibility via `evaluator_context.suggested_edits`.

## ADDED Requirements
### Requirement: RevisionAdvisor-Input-Contract
The advisor MUST ingest NS-EVAL-001/002/004 outputs plus CE high-signal summary and TOON/Template context, validate they reference the same scene/chapter, and mark `mode=degraded` with explicit gaps when any required block is missing or stale.

#### Scenario: Degraded mode without TOON linkage
- **WHEN** evaluator outputs are present but template_id/beats from TOON are missing or outdated
- **THEN** the advisor SHALL continue, set `mode=degraded`, surface a warning in `warnings`, and avoid emitting beat-specific patch_targets while still generating suggestions anchored to CE summary spans.

### Requirement: RevisionAdvisor-Partial-Beats-Signal
The advisor MUST read `template.metadata.partial_beats` when forming suggestions: metadata.partial_beats=true SHALL route to degraded/repair posture (flag regeneration need, avoid over-precise beat targets, propose beat restoration), while metadata.partial_beats=false allows normal beat-specific targeting without added penalties.

#### Scenario: Partial beats trigger repair-focused guidance
- **WHEN** evaluator inputs reference a template whose metadata.partial_beats=true
- **THEN** the advisor SHALL note the incompleteness in warnings, avoid brittle beat-level patch_targets unless verified, and prioritize recommendations to restore/validate beats before other issue fixes; normal beat-specific guidance resumes when metadata.partial_beats=false

### Requirement: RevisionAdvisor-Suggestion-Structure
Each suggestion block MUST include at minimum: `suggestion_id`, `issue_type`, `trigger_signals` (scores + rationales with source refs), `patch_targets` (scene_id/beat_id + CE pattern_features + template_id/source_refs when available), `recommended_actions` (ordered steps), `expected_effect`, `priority`, `confidence`, and `guardrails/risks`.

#### Scenario: Structured suggestion emitted
- **WHEN** the advisor outputs guidance
- **THEN** each suggestion SHALL expose the required fields (ids, issue_type, triggers, targets, actions, effect, priority, confidence, guardrails) so StoryEngine or human editors can route or apply them without additional parsing.

### Requirement: RevisionAdvisor-HowToFix-Ruleset
The advisor MUST apply deterministic how-to-fix rules per issue type: hook (<4/10 or hook subscore <0.5) → propose tension/curiosity at opening beats; pacing (<5/10 or drift >1 beat) → trim/reorder beats to TOON order; conflict (<5/10 or missing critical pattern_features) → add/raise opposing force at conflict beats; emotion (curve flat vs. TOON) → insert affect turns aligned to valence trajectory; clarity (<6/10 or semantic penalties) → add grounding/causal links referencing CE entities.

#### Scenario: Low hook triggers targeted fix
- **WHEN** hook_strength=3.5 and quality predictor hook subscore=0.4
- **THEN** the advisor SHALL emit a hook suggestion that targets the opening beat, cites CE hook cues, and recommends a curiosity gap or stakes preview with expected_effect describing hook score lift.

### Requirement: RevisionAdvisor-Template-And-CE-Alignment
Suggestions MUST preserve Template Layer Glue lineage: patch_targets SHALL reference template_id/source_refs and CE pattern_features; recommended_actions SHALL avoid violating scene_type or required pattern_features, calling out substitutions only when allowed with rationale.

#### Scenario: Missing critical pattern_features restored
- **WHEN** pattern_fit_scorer reports missing critical features and beat_alignment_map shows gaps at conflict beats
- **THEN** the advisor SHALL generate a conflict suggestion that names the missing CE pattern_features, points to the affected beats (template_id + beat_id), and recommends reinstating or substituting them while keeping scene_type intact.

### Requirement: RevisionAdvisor-Priority-And-Plan
The advisor MUST compute `priority` per suggestion (P0 blocking, P1 important, P2 optional) based on severity of score deficits, presence of critical template/CE gaps, and confidence, and it SHALL output `summary_plan` ordering suggestions with dependencies noted.

#### Scenario: Plan orders blocking fixes first
- **WHEN** both clarity and pacing issues are detected, with clarity below threshold and conflicts missing critical features
- **THEN** the advisor SHALL mark clarity/conflict fixes as P0, pacing as P1, and emit a `summary_plan` sequencing P0 suggestions before P1 with dependency notes (e.g., apply grounding before reordering beats).

### Requirement: RevisionAdvisor-StoryEngine-Consumption
Outputs MUST be shaped for StoryEngine Payload v3: suggestions and summary_plan SHALL be written to `evaluator_context.suggested_edits` with references to `template_context`/`toon_scene_structure` nodes, and SHALL NOT mutate StoryEngine flows directly (spec-only touchpoint).

#### Scenario: StoryEngine receives consumable suggestions
- **WHEN** the advisor finishes
- **THEN** it SHALL provide `suggestions[]` and `summary_plan` formatted to drop into `evaluator_context.suggested_edits`, including node references (template_id, beat_id) and apply_mode flags, enabling StoryEngine or human editors to enact revisions without further transformation.
