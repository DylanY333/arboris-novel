# Evaluator Context Specification v1 (NS-EVAL-001 Delta)

## Delta v1 — evaluator_context Canonical Schema (Frozen)
- Canonical source for `evaluator_context` (snake_case) across Evaluator, StoryEngine, Orchestrator, Revision Advisor, and Debug Glue; the name MUST NOT be aliased (e.g., eval_context/evaluation_context are invalid).
- Canonical dimension set is fixed to {hook, pacing, conflict, emotion, clarity} realized as `scene_scores.{hook_strength, pacing_tightness, conflict_intensity, emotional_curve, clarity_coherence}`. All five dimension objects are REQUIRED and each MUST contain `score` and `rationale`; `evidence` is OPTIONAL and MAY be empty.
- Required top-level fields: `overall_score`, `mode`, and `scene_scores` containing the five canonical dimensions. Optional fields (`warnings`, `rubric_refs`, `suggested_edits`, `inputs_used`) MAY be omitted or empty without violating the contract.
- Unknown field rule (frozen): consumers MUST ignore unknown future fields while preserving canonical fields; producers MAY add optional fields but MUST NOT rename or drop canonical ones.
- Canonical structure (JSON-like, snake_case):
```
evaluator_context {
  overall_score: number (0-100) REQUIRED
  mode: "full" | "degraded" REQUIRED
  scene_scores: object REQUIRED {
    hook_strength: { score: number 0-10 REQUIRED, rationale: string REQUIRED, evidence: string[] OPTIONAL }
    pacing_tightness: { score: number 0-10 REQUIRED, rationale: string REQUIRED, evidence: string[] OPTIONAL }
    conflict_intensity: { score: number 0-10 REQUIRED, rationale: string REQUIRED, evidence: string[] OPTIONAL }
    emotional_curve: { score: number 0-10 REQUIRED, rationale: string REQUIRED, evidence: string[] OPTIONAL }
    clarity_coherence: { score: number 0-10 REQUIRED, rationale: string REQUIRED, evidence: string[] OPTIONAL }
  }
  warnings: string[] OPTIONAL (may be empty)
  rubric_refs: string[] OPTIONAL (e.g., evaluator rubric identifiers)
  suggested_edits: string[] OPTIONAL (pass-through from revision advisors)
  inputs_used: object OPTIONAL (e.g., ce_signals, pattern_features, beat_count, emotional_valence, scene_type, ce_summary_present)
}
```
- Canonical interpretation of dimensions: `hook_strength`→hook, `pacing_tightness`→pacing, `conflict_intensity`→conflict, `emotional_curve`→emotion, `clarity_coherence`→clarity. Downstream readers MUST NOT introduce new aliases or casing variants when traversing these paths.

## ADDED Requirements
### Requirement: EvaluatorContext-Canonical-Schema-Freeze
Evaluator, StoryEngine, Orchestrator, Revision Advisor, and Debug Glue MUST share the frozen `evaluator_context` schema defined above; payload_v3 MUST carry the object without renaming fields; non-canonical aliases are prohibited and unknown extra fields SHALL be ignored by consumers.

#### Scenario: Evaluator output to StoryEngine payload_v3
- **GIVEN** Scene Evaluator completes and emits scores
- **WHEN** StoryEngine writes evaluator_context into payload_v3/debug_snapshot
- **THEN** it MUST include `overall_score`, `mode`, and the five `scene_scores` keys (hook_strength/pacing_tightness/conflict_intensity/emotional_curve/clarity_coherence) with `score` and `rationale`; optional `evidence` MAY be empty and `warnings`/`rubric_refs`/`suggested_edits`/`inputs_used` MAY be omitted when empty

#### Scenario: Orchestrator reads canonical fields only
- **GIVEN** Orchestrator receives evaluator_context from upstream evaluation
- **WHEN** it inspects `hook_strength`/`pacing_tightness`/`conflict_intensity`/`emotional_curve`/`clarity_coherence`
- **THEN** it SHALL rely only on these canonical fields and ignore any unknown or aliased fields; missing required `scene_scores` or `mode`/`overall_score` MUST be treated as invalid or degraded input (fail closed or mark degraded without inventing aliases)

#### Scenario: Revision Advisor consumes canonical signals
- **GIVEN** Revision Advisor consumes evaluator_context to propose revisions
- **WHEN** it reads clarity/pacing/conflict signals from `scene_scores.clarity_coherence`/`pacing_tightness`/`conflict_intensity`
- **THEN** it MUST use the canonical field paths, reject aliases or different casing, and degrade gracefully when optional `evidence` or `warnings` are absent without fabricating fields; absence of required `score`/`rationale` SHALL be treated as invalid input

#### Scenario: Debug panel preserves serialized evaluator_context
- **GIVEN** Debug Glue serializes payload_v3 for a debug panel or context inspector
- **WHEN** it renders `evaluator_context`
- **THEN** the object MUST be passed through without renaming or restructuring; required fields remain intact, optional arrays MAY be empty or absent, and unknown fields remain untouched but are ignored by the UI
