# Orchestrator v3 Specification v1 (NS-RAG-015)

## 1. Purpose
- Extend Orchestrator v2 (template-aware) into an intent-aware, evaluator-aware orchestrator that can steer generation toward desired tone/tension/pacing/emotional arcs while reacting to evaluator feedback.
- Combine Template Ranking (NS-RAG-046) with Scene Evaluator (NS-EVAL-001) and Pattern Fit Scorer (NS-EVAL-002) signals to produce multi-objective, traceable scoring for template and RAG selection.
- Serve StoryEngine Payload v3 and TOON/CE pipelines with richer `orchestrator_context` (iterations, traces, scores) for rerank, rollback, and audit.

## 2. Inputs and Signals
- Required: `scene_type`, CE/TOON pattern_features, Template Library candidates (with quality_score/source_refs), StoryEngine `orchestrator_context` (prior iterations if any).
- Intent signals (author or system provided): `tone` (e.g., 緊張/輕鬆/爆發/甜寵), `tension_curve`, `pacing_expectation`, `emotional_arc` (start→mid→end valence).
- Evaluator signals: Scene Evaluator scores (`hook_strength`, `pacing_tightness`, `conflict_intensity`, `emotional_curve`, `scene_clarity`) and Pattern Fit Scorer outputs (`pattern_fit_score`, subscores, penalties, beat_alignment_map).
- Optional: worldbook_hints, conflict ruleset weights, prior iteration rejection reasons.

## 3. Intent Signal Handling
- `tone`: desired surface texture (voice/atmosphere) mapped to template pattern_features and RAG filter tags.
- `tension_curve`: expected build/release profile; used to favor templates whose beats/emotional_valence match curve inflection.
- `pacing_expectation`: target tempo (tight vs. leisurely) mapped to beat density and Scene Evaluator pacing_tightness.
- `emotional_arc`: expected valence trajectory (e.g., rise → crash → recovery) mapped to template emotional_valence and Pattern Fit semantic_overlap checks.

## 4. Evaluator-Aware Ranking
- Scene Evaluator signals act as runtime quality feedback: low `hook_strength` or `scene_clarity` trigger rerank/iteration; high `conflict_intensity` boosts conflict-driven intents.
- Pattern Fit Scorer signals capture structural/intent alignment to templates; penalties propagate into orchestrator scores to avoid misfit templates.
- Template Ranking (NS-RAG-046) supplies baseline scores from library quality_score, source_refs reliability, and pattern_feature coverage; Orchestrator v3 layers intent/evaluator adjustments on top.

## 5. Multi-Objective Scoring Model (Spec-only)
- Components (normalized 0–1 unless stated):
  - `template_rank_score` (from NS-RAG-046 / library quality_score normalized)
  - `intent_match_score` (tone+tension_curve+pacing_expectation+emotional_arc alignment)
  - `evaluator_feedback_score` (Scene Evaluator dimensions mapped to intent priorities)
  - `fit_score` (`pattern_fit_score` / 100 with penalties applied)
  - `retrieval_support_score` (RAG hit quality/coverage when present)
- Proposed formula:  
  `total_score = 100 * (0.30*template_rank_score + 0.25*intent_match_score + 0.20*fit_score + 0.15*evaluator_feedback_score + 0.10*retrieval_support_score) - penalties`  
  Penalties include: missing intent signals (-5 each), evaluator degraded mode (-10), scene_type conflict (-15), stale template metadata (-8).
- Scores and penalties MUST be recorded per candidate to enable deterministic reruns and audits.

## 6. Operational Flow
1) Intake request with intent signals, scene_type, CE/TOON features, and optional worldbook_hints.  
2) Retrieve template candidates via Template Library by scene_type + pattern_features; compute baseline Template Ranking scores.  
3) Compute intent_match_score against tone/tension/pacing/emotional_arc and prune mismatched templates (configurable threshold).  
4) If evaluator_context present, adjust scores using Scene Evaluator + Pattern Fit outputs; otherwise mark evaluator mode as degraded.  
5) Aggregate multi-objective `total_score`, select top templates, attach rerank rationale, and assemble orchestrator_context (iterations[], selection_reason, per-signal contributions, penalties).  
6) On negative evaluator feedback (below thresholds), trigger a second-pass iteration with updated penalties, exclusion lists, or relaxed intent tolerance, and append trace.

## 7. Outputs
- `template_candidates[]`: id, scene_type, per-signal scores (template_rank_score, intent_match_score, fit_score, evaluator_feedback_score, retrieval_support_score), total_score, selection_reason, penalties, source_refs.
- `rag_hits[]` (optional): ranked snippets with source_refs, selection_reason, and mapping to intent/evaluator gaps they cover.
- `orchestrator_context`: iterations trace (inputs, scoring weights, rejected reasons), evaluator-aware adjustments, and template-to-beat mapping for downstream TOON/StoryEngine.

## 8. Beats Completeness Signal
- Orchestrator v3 MUST read `template.metadata.partial_beats` on every candidate; this flag is the sole beats completeness indicator.
- Decision use: metadata.partial_beats=true SHALL act as a weak negative/regen signal—demote confidence, prefer regeneration/repair, or route to pattern_features-first strategies; metadata.partial_beats=false MAY unlock beats-dependent intents with no degradation.
- Scoring guidance: partial_beats adjustments are layered after baseline Template Ranking; they SHOULD not override hard scene_type/intent conflicts but MUST be recorded in selection_reason and orchestrator_context.

## ADDED Requirements
### Requirement: OrchestratorV3-Intent-Aware-Orchestration
Orchestrator v3 MUST ingest intent signals (`tone`, `tension_curve`, `pacing_expectation`, `emotional_arc`) and use them to filter and rerank templates/RAG hits, preferring candidates whose beats/emotional_valence and pattern_features match the requested intent profile.

#### Scenario: Tone and tension drive selection
- **WHEN** a request specifies `tone=緊張`, `tension_curve=steady-rise`, and `pacing_expectation=tight`
- **THEN** the orchestrator SHALL prioritize templates tagged with high-tension beats and tight pacing, demote relaxed templates, and return selection_reason citing tone/tension alignment

### Requirement: OrchestratorV3-Partial-Beats-Decision-Signal
Orchestrator v3 MUST treat `template.metadata.partial_beats` as a decision signal in candidate selection/rerank: templates with metadata.partial_beats=true are lower-confidence or regeneration candidates relative to metadata.partial_beats=false templates, with the adjustment recorded in selection_reason and orchestrator_context.

#### Scenario: Partial beats demoted with regen marker
- **GIVEN** a candidate set where some templates carry metadata.partial_beats=true and others metadata.partial_beats=false
- **WHEN** Orchestrator v3 computes total_score and selection_reason
- **THEN** templates with metadata.partial_beats=true SHALL receive a downgrade or regeneration marker compared to complete-beats templates, and the reasoning SHALL be captured in selection_reason/orchestrator_context without altering the baseline ranking formula

### Requirement: OrchestratorV3-Template-Ranking
Orchestrator v3 MUST apply Template Ranking (NS-RAG-046) as the baseline ordering, incorporating Template Library `quality_score`, source_refs reliability, and pattern_feature coverage before layering intent/evaluator adjustments.

#### Scenario: Baseline rank precedes adjustments
- **WHEN** three templates are fetched for a given scene_type
- **THEN** the orchestrator SHALL compute baseline ranks using NS-RAG-046 rules, expose those scores, and only then apply intent/evaluator adjustments to produce the final total_score ordering

### Requirement: OrchestratorV3-Evaluator-Aware-Rerank
Orchestrator v3 MUST consume Scene Evaluator scores (`hook_strength`, `pacing_tightness`, `conflict_intensity`, `emotional_curve`, `scene_clarity`) and Pattern Fit Scorer outputs to adjust template ranking, penalizing candidates linked to low hook/pacing or poor fit, and triggering iteration when evaluator thresholds are unmet.

#### Scenario: Low hook triggers rerank
- **WHEN** evaluator_context reports `hook_strength=3/10` for the current template and Pattern Fit penalties indicate missing beats
- **THEN** the orchestrator SHALL demote that template, boost alternatives with higher hook priors, and (if no candidate meets the hook threshold) start a new iteration excluding the low-hook template set

### Requirement: OrchestratorV3-Multi-Objective-Scoring
Orchestrator v3 MUST compute `total_score` using the defined multi-objective formula (template_rank_score, intent_match_score, fit_score, evaluator_feedback_score, retrieval_support_score, penalties), store per-signal contributions, and clamp outputs to [0,100].

#### Scenario: Score composed with penalties
- **WHEN** a candidate has template_rank_score=0.8, intent_match_score=0.9, fit_score=0.75, evaluator_feedback_score=0.7, retrieval_support_score=0.6, and a -5 penalty for missing pacing intent
- **THEN** total_score SHALL be 100*(0.30*0.8 + 0.25*0.9 + 0.20*0.75 + 0.15*0.7 + 0.10*0.6) - 5 = 76.25, recorded alongside each component and penalty

### Requirement: OrchestratorV3-Iterative-Traceability
Orchestrator v3 MUST maintain an `iterations[]` trace capturing inputs (intent signals, evaluator_context, penalties), candidate lists, scores, and rejection reasons per round, exposing them via `orchestrator_context` for StoryEngine replay and audit.

#### Scenario: Negative feedback triggers second pass
- **WHEN** the first pass fails hook/conflict thresholds (per evaluator_context)
- **THEN** the orchestrator SHALL append an iteration entry with failure reasons, rerun selection with updated penalties or relaxed intent tolerance, and include both passes in orchestrator_context.iterations[] for downstream consumers

### Requirement: OrchestratorV3-Output-Payload
Orchestrator v3 MUST return `template_candidates[]` with per-signal scores, `rag_hits[]` (if retrieved), and `orchestrator_context` that links templates to beats/pattern_features and evaluator feedback, enabling StoryEngine to inject the selection_reason and traces into payload v3.

#### Scenario: Payload includes ranked templates and traces
- **WHEN** Orchestrator v3 responds to StoryEngine
- **THEN** it SHALL provide the top-ranked template list (with total_score and component scores), any supporting rag_hits, and an orchestrator_context block that references template_id, source_refs, pattern_features, evaluator adjustments, and iteration history

## Builder Summary
- Model intent-aware retrieval/ranking using tone/tension/pacing/emotional_arc against Template Library features and emotional_valence curves.
- Layer Template Ranking (NS-RAG-046) as baseline, then adjust with Scene Evaluator + Pattern Fit signals and apply the multi-objective scoring formula with penalties.
- Support iterative reruns when evaluator thresholds fail, and emit full orchestrator_context traces with per-signal contributions for StoryEngine/QA reuse.
