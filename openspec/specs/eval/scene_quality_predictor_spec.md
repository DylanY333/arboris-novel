# Scene Quality Predictor Specification v1 (NS-EVAL-004)

## 1. Purpose and Positioning
- Provide an LLM-based (or hybrid ML) predictor that scores overall scene quality (hook/focus/pacing/immersiveness) beyond the rule-based NS-EVAL-001/002/003 evaluators.
- Act as a consolidated quality signal feeding NS-EVAL-005 Revision Advisor while leaving StoryEngine and Orchestrator pipelines untouched.
- Consume CE-aligned signals, template context, and raw chapter/scene text to produce a normalized 0–100 quality score with confidence.

## 2. Scope
- In-scope: scoring single scenes or scene-length chapter spans; fusing LLM critique outputs, embeddings, and CE-weighted signals; normalized scoring and confidence estimation.
- Out-of-scope: modifying StoryEngine payloads, orchestration flows, or template selection logic; generation or rewriting.

## 3. Inputs (Schema)
- `chapter_context`: { `chapter_id`, `scene_id?`, `text` (raw scene or chapter span), `lang`, `span_refs` }.
- `template_context`: { `template_id`, `scene_type`, `beats[]`, `emotional_valence[]`, `pattern_features[]`, `source_refs` } (optional but preferred).
- `ce_signals`: { `high_signal_summary`, `pattern_features[]` with weights, `salient_entities`, `risk_flags` }.
- `eval_settings`: { `model_profile` (LLM or hybrid), `embedding_profile?`, `normalization_profile`, `degraded_mode_policy`, `prompt_variants?` }.
- `trace_meta`: { `request_id`, `trigger_reason`, `timestamp` }.

## 4. Outputs (Schema)
- `quality_score` (0–100, clamped), `confidence` (0–1).
- `subscores`: { `hook`, `focus/clarity`, `pacing`, `immersiveness` } each 0–1 plus short rationale.
- `feature_evidence`: grouped evidence per feature source (LLM critiques, embeddings, CE-weighted signals) with IDs/refs.
- `mode`: { `full` | `degraded` }, `warnings[]`, `normalization_trace`, `score_fusion_trace`.
- Export notes: outputs are produced standalone; no StoryEngine payload mutations are performed here.

## 5. Feature Groups
- LLM embeddings: embedding vectors or similarity scores against quality exemplars/templates; capture semantic closeness to high-quality scenes.
- LLM critique outputs: multi-turn or single-pass critiques yielding dimension-level scores (hook/focus/pacing/immersiveness) and rationales.
- CE-weighted signals: CE pattern_features and high_signal_summary mapped to the four dimensions with CE-provided weights; CE critical features are amplified.

## 6. Scoring Formula (Spec-only)
- Per-dimension normalized scores `d ∈ {hook, focus, pacing, immersiveness}` computed as weighted combination of: `w_embed*d_embed + w_critique*d_critique + w_ce*d_ce` after min-max/robust z normalization per profile.
- Final `quality_score = 100 * (α_hook*hook + α_focus*focus + α_pacing*pacing + α_immersiveness*immersiveness) - penalties`, clamped [0, 100].
- `confidence` derives from variance across prompt_variants/ensembles and agreement among feature groups; low agreement lowers confidence even if score is high.
- Penalties: missing CE critical features, stale template_context, or out-of-distribution embeddings reduce the fused score but are recorded in `warnings`.

## 7. Evaluator Pipeline Stages
1) LLM inference: run critique prompt(s) and embedding lookups; capture raw dimension scores and rationales.
2) Normalization: apply profile-specific scaling (e.g., min-max or robust z) to raw scores and penalties; mark degraded mode if required inputs absent.
3) Score fusion: fuse normalized dimension scores using α-weights, apply penalties, compute confidence, and assemble evidence traces.

## Builder Summary
- Build an LLM/hybrid evaluator that ingests chapter text + template context + CE signals, runs critique + embedding passes, normalizes outputs, and fuses them into a 0–100 quality score with confidence.
- Maintain clear evidence traces per feature group, degraded-mode handling, and penalties for missing/stale inputs, without touching StoryEngine/Orchestrator plumbing.
- Provide subscores for hook/focus/pacing/immersiveness plus rationales and mode/warning flags consumable by NS-EVAL-005 Revision Advisor.

## ADDED Requirements
### Requirement: QualityPredictor-Input-Contract
The predictor MUST accept `chapter_context`, `template_context` (optional but validated when present), `ce_signals`, and `eval_settings`; it SHALL refuse full-mode scoring when CE signals are missing or stale and record `mode=degraded` with explicit warnings.

#### Scenario: Degraded mode without CE signals
- **WHEN** a scene is submitted without CE high_signal_summary or pattern_features
- **THEN** the predictor SHALL run in `mode=degraded`, record the missing CE inputs in `warnings`, and continue scoring using only LLM critiques and embeddings with penalties applied.

### Requirement: QualityPredictor-Partial-Beats-Handling
The predictor MUST consult `template.metadata.partial_beats` when template_context is present: metadata.partial_beats=true SHALL down-weight beats-dependent cues (pacing/hook contributions) and emit a warning rather than invent beats; metadata.partial_beats=false SHALL treat beats as complete with no penalty.

#### Scenario: Partial beats reduce beat-weighted evidence
- **WHEN** quality prediction runs with template_context where metadata.partial_beats=true
- **THEN** the predictor SHALL reduce reliance on beat-aligned evidence for hook/pacing, surface the warning in outputs, and only apply full beat-weighted fusion when metadata.partial_beats=false

### Requirement: QualityPredictor-Feature-Fusion
The predictor MUST compute dimension scores by combining LLM embeddings, LLM critique outputs, and CE-weighted signals, applying configurable weights per dimension and documenting each source’s contribution in `feature_evidence`.

#### Scenario: All feature sources contribute
- **WHEN** CE signals, embeddings, and LLM critiques are available
- **THEN** each dimension score SHALL record source contributions (e.g., CE weight, embedding similarity, critique rating) in `feature_evidence`, and the fused score SHALL reflect all three sources per configured weights.

### Requirement: QualityPredictor-Scoring-Formula
The predictor MUST produce `quality_score` in [0, 100] using the fused dimension scores and α-weights, subtract penalties for missing/stale inputs or out-of-distribution embeddings, and emit `confidence` based on cross-source agreement and prompt_variant variance.

#### Scenario: Score and confidence computed with penalties
- **WHEN** hook/focus/pacing/immersiveness subscores are fused and embeddings show distribution drift
- **THEN** the predictor SHALL apply the drift penalty before clamping to [0, 100], compute confidence from agreement/variance signals, and expose both in the output schema.

### Requirement: QualityPredictor-Pipeline-Stages
The predictor MUST execute the three-stage pipeline (LLM inference → normalization → score fusion) and expose a `normalization_trace` and `score_fusion_trace` detailing stage inputs/outputs for auditability.

#### Scenario: Traces emitted per stage
- **WHEN** a prediction run completes
- **THEN** the response SHALL include normalization_trace showing scaling/penalties applied and score_fusion_trace showing α-weights, penalties, and clamping, enabling offline audit.

### Requirement: QualityPredictor-Output-Contract
The predictor MUST output `quality_score`, `confidence`, per-dimension subscores with rationales, `feature_evidence`, `mode`, and `warnings`, formatted to remain independent of StoryEngine payload mutations while remaining consumable by NS-EVAL-005 Revision Advisor.

#### Scenario: Outputs ready for Revision Advisor
- **WHEN** a prediction is produced
- **THEN** the response SHALL include the full output schema fields, with rationales and evidence grouped by feature source, so NS-EVAL-005 can consume the signal without additional transformation.
