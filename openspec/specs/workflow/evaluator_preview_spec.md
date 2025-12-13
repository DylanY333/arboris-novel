# Evaluator Preview Specification v1 (NS-WF-004)

## 1. Purpose and Scope
- Define how WritingDesk surfaces evaluator signals before scene generation so authors can inspect hook/pacing/conflict/emotion/clarity quality without altering StoryEngine pipeline behavior.
- Cover UI/UX for radar + score panels + ranking-based suggestions, and the data flow that binds StoryEngine payload v3/evaluator_context to the preview UI.
- Scope is spec-only (UI/UX + data flow); StoryEngine/Orchestrator pipelines and evaluators are not modified.

## 2. UI Surfaces (WritingDesk)
- Quality Radar: five-axis radar for hook_strength, pacing_tightness, conflict_intensity, emotional_curve, scene_clarity/coherence; shows numeric scores, thresholds, and degraded badges when inputs are stale/missing.
- Score Cards: one card per dimension with score, rationale snippet, evidence refs (CE/TOON/template), and freshness chips (from payload timestamps or mode).
- Ranking Suggestions: ordered list sourced from Template Ranking/Orchestrator v3 signals showing top candidates or reroute suggestions with selection_reason, total_score, and evaluator/context deltas; includes a “why” tooltip and links to template_id/source_refs.
- Action affordances: refresh/regen triggers re-fetch of payload_v3 preview; warnings appear when preview is degraded or older than the current outline selection.

## 3. Data Flow (payload_v3 → UI)
1) StoryEngine/Orchestrator assembles `payload_v3` per storyengine_glue_spec, including `template_context`, `orchestrator_context.template_candidates`, and any available `evaluator_context.scene_scores` (or degraded stubs).
2) WritingDesk requests the payload preview for the selected scene_type/outline node before generation and caches the payload version.
3) UI binding:
   - Radar + score cards read from `evaluator_context.scene_scores[]` (scores, rationales, rubric_refs, mode). If absent, fall back to template_context.quality_score or mark degraded.
   - Ranking suggestions derive from `orchestrator_context.template_candidates` (total_score, selection_reason, evaluator adjustments) and surface template_id/source_refs.
   - Freshness badges read timestamps/iteration ids from `orchestrator_context.iterations[]` or evaluator_context metadata.
4) On user-triggered refresh/rerank, WritingDesk invalidates the cached payload, fetches the latest preview, and rebinds the UI surfaces atomically to avoid mixed-version displays.

## 4. Refresh Rules
- New outline selection or scene_type change → reset preview to loading, fetch payload_v3 preview, then render radar/cards/suggestions together.
- Regenerate/rerank → wait for updated payload_v3 (or evaluator rerun) before replacing UI; show “stale” state if old data remains for >N seconds.
- Missing evaluator_context → render degraded mode with explicit badge and do not block generation; once evaluator returns, hot-swap radar/cards while preserving user’s template selection unless scene_type changed.

## Builder Summary
- Model WritingDesk pre-generation surfaces: quality radar, per-dimension score cards with rationales, and ranking-based suggestion list tied to template candidates.
- Bind UI to StoryEngine payload_v3 fields (`evaluator_context.scene_scores`, `template_context.quality_score`, `orchestrator_context.template_candidates/iterations`) with degraded fallbacks and freshness indicators.
- Define refresh rules for outline changes, regenerate/rerank events, and evaluator latency so previews stay consistent without altering StoryEngine or Orchestrator pipelines.

## ADDED Requirements

### Requirement: EvaluatorPreview-PreGeneration-Visibility
WritingDesk MUST present an evaluator preview (radar + score cards + suggestions) before triggering scene generation, using the latest payload_v3 snapshot for the selected outline node/scene_type.

#### Scenario: Preview visible before generate
- **WHEN** an author opens a scene and payload_v3 is available for that node
- **THEN** WritingDesk SHALL render the evaluator preview (radar, score cards, ranking suggestions) using that payload, without requiring generation to start

### Requirement: EvaluatorPreview-Radar-And-Cards
WritingDesk MUST render a five-axis radar and per-dimension score cards from `evaluator_context.scene_scores` (hook_strength, pacing_tightness, conflict_intensity, emotional_curve, scene_clarity/coherence), showing score, rationale snippet, rubric_refs/evidence, and mode/freshness badges; if evaluator_context is absent or degraded, the UI SHALL mark the state and avoid fabricating scores.

#### Scenario: Radar rendered with degraded fallback
- **WHEN** payload_v3 contains evaluator_context.scene_scores with mode=full and timestamps
- **THEN** the radar and cards SHALL plot the five scores, show rationale snippets with rubric_refs, and display freshness; if scene_scores are missing, the UI SHALL render a degraded badge and leave scores blank rather than synthesizing values

### Requirement: EvaluatorPreview-Ranking-Suggestions
WritingDesk MUST surface a ranking-based suggestion list derived from `orchestrator_context.template_candidates` (total_score, selection_reason, evaluator adjustments, template_id/source_refs), ordered by total_score and annotated with the evaluator/context deltas that influenced the rank.

#### Scenario: Suggestions cite ranking rationale
- **WHEN** orchestrator_context includes template_candidates with total_score and selection_reason
- **THEN** WritingDesk SHALL list the top candidates as suggestions, each showing template_id/source_refs, total_score, and a tooltip summarizing selection_reason and evaluator-derived adjustments

### Requirement: EvaluatorPreview-Payload-Binding
WritingDesk MUST bind preview surfaces directly to payload_v3 fields without mutating StoryEngine/Orchestrator behavior: radar/cards read evaluator_context.scene_scores (or template_context.quality_score fallback), suggestions read orchestrator_context.template_candidates, and freshness uses orchestrator_context.iterations metadata.

#### Scenario: UI binds without pipeline changes
- **WHEN** WritingDesk receives payload_v3
- **THEN** it SHALL populate the radar/cards/suggestions from the specified fields only, refrain from altering payload contents, and clearly mark degraded mode when evaluator_context is missing

### Requirement: EvaluatorPreview-Refresh-Consistency
WritingDesk MUST refresh all preview surfaces atomically when the author triggers rerank/regenerate or changes outline selection: invalidate cached payload, fetch the newest payload_v3, and only then replace radar/cards/suggestions together to avoid mixed-version UI; stale data older than the current selection SHALL be badged as such.

#### Scenario: Rerank updates preview together
- **WHEN** the author clicks rerank/regenerate
- **THEN** WritingDesk SHALL request the updated payload_v3, suppress prior radar/cards/suggestions until the fetch completes, and render all three surfaces from the same payload version with stale badges cleared

## Delta — NS-WF-004-Impl SSOT Freeze (Scope/Paths/Evidence)
- This delta freezes the consume-only bindings, carriers, and scope for NS-WF-004-Impl; it is append-only governance and MUST be applied without schema/API changes.

### Frozen Consume-Only Paths (verbatim)
- Consumers MUST ONLY read evaluator preview data from these SSOT paths:
  - evaluator_context: `payload_v3.evaluator_context`
  - warnings: `payload_v3.orchestrator_context.warnings[]`
  - decision_trace: `payload_v3.orchestrator_context.decision_trace`
- Forbidden Paths (MUST NOT):
  - `metadata.*`
  - top-level warnings
  - `decision_trace_ref` / `warningRef` / any `decision*` / `warning*` aliases
  - any path not exactly matching the three SSOT paths above

### Frozen Scope (PATH A — canonical; only this scope is allowed)
- Only this scope is allowed; any other file changes are scope violations.
- Canonical WritingDesk scope:
  - `frontend/src/components/EvaluatorPreviewPanel.vue`
  - `frontend/src/views/WritingDesk.vue`
  - `frontend/tests/components/EvaluatorPreviewPanel.test.ts`
  - (conditional, only if required) `frontend/src/stores/storyEngineStore.ts`
  - (conditional, only if required) `frontend/src/api/storyEngine.ts`

### Evidence Sources (Repo-local SSOT)
- Evidence must be obtained by opening these repo files directly; github-code MCP is optional and failure/no-results MUST NOT be treated as evidence missing if the files exist locally.
- If the file exists but the required key lines are not present, STOP and request Spec/Schema delta.
- Required repo-local sources:
  - `openspec/specs/workflow/evaluator_preview_spec.md` (NS-WF-004 preview contract/degrade rules)
  - `openspec/specs/eval/scene_evaluator_spec.md` (NS-EVAL-001 evaluator_context canonical keys)
  - `backend/app/schemas/rag_author.py` (orchestrator_context warnings/decision_trace carrier)
  - `backend/app/schemas/story_engine.py` (`payload_v3` slots including evaluator_context + orchestrator_context)

### Reviewer Submission Pack (Mandatory for NS-WF-004-Impl)
- Provide minimal diff OR full content for ALL changed scope files listed above.
- Include evidence excerpts (each 6–12 lines verbatim, preserve newlines, include heading lines).
- Supply EXACTLY ONE test command (choose frontend OR backend).
- List Files changed / Files NOT changed (within scope).
- Add Scope/Files Self-Audit statement that summary claims match delivered diffs exactly.
