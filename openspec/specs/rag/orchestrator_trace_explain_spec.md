# Orchestrator Decision Trace & Explain Specification v1 (NS-RAG-019)

## Purpose
- Provide a single-source-of-truth (SSOT) decision trace for the Orchestrator decision layer so Debug Panel and Evaluator Preview can explain why specific templates/materials were selected or discarded.
- Record how the Orchestrator consumes existing ranking/material information (NS-RAG-012 Search/Ranking Trace, NS-RAG-018 Material Grouping, NS-RAG-015 Orchestrator v3) without redefining their schemas.

## Scope
- Covers decision-layer trace structure for selection/discard decisions across templates and materials.
- Defines deterministic ordering, degraded-mode expression, and consumer-facing interfaces for explainability.

## Non-Goals
- No changes to NS-RAG-012 Search/Ranking Trace schema or calculations; only references via `ranking_trace_ref`.
- No ranking formula definitions or alterations; scoring_factors here are explain-only.
- No UI implementation; only non-normative ordering guidance for viewers.

## Terminology
- **Ranking Trace (NS-RAG-012 series)**: Existing search/ranking traces (e.g., NS-RAG-012-C ranking_movement) that capture retrieval/ranking computation details. Remains authoritative for ranking schemas and scoring.
- **Decision Trace (NS-RAG-019)**: This spec’s deterministic record of orchestrator-level selection/discard decisions, consuming outputs from NS-RAG-012/015/018 without copying or mutating their schemas.

## Decision Trace Schema (SSOT)
- Top-level shape (normative, JSON-serializable):
```json
{
  "trace_id": "deterministic-key",          // stable composite (e.g., request_id + orchestrator_iteration); timestamps/uuids not sole key
  "trace_version": "v1",
  "decision_layer": "orchestrator",
  "inputs": {
    "author_intent_ref": "ref-to-NS-WF-003/author_scene_request",
    "asr_snapshot_ref": "ref-to-existing-ASR-payload-if-present",
    "material_groups_summary": [            // references NS-RAG-018 canonical group keys
      {"group_key": "template_context|character_context|worldbook_context|prior_events|constraints", "count": 3, "coverage_notes": "optional text"}
    ],
    "ranking_trace_ref": "ranking-trace-id-or-pointer"   // pointer into NS-RAG-012 trace; no embedding of NS-RAG-012 fields
  },
  "scoring_factors": [
    {
      "code": "factor_code",                // deterministic code; sorted lexicographically
      "name": "human-readable label",
      "weight": 0.2,                        // optional; for explain-only, not a new formula
      "evidence_refs": ["inputs.material_groups_summary[0]", "ranking_trace_ref"],
      "notes": "free-text explanation",
      "explain_only": true                  // MUST NOT redefine ranking formula; marks narrative-only factors
    }
  ],
  "selected_items": [
    {
      "item_type": "template|material",
      "item_id": "canonical id",
      "source_refs": ["template_library", "material_group_key"],
      "score_breakdown": {"from_ranking_trace": "optional pointer or scalar"},   // optional, mirrors referenced ranking values without redefining schema
      "reasons": [
        {"reason_code": "relevance_high", "evidence_refs": ["ranking_trace_ref", "scoring_factors[0]"], "notes": "optional"}
      ]
    }
  ],
  "discarded_items": [
    {
      "item_type": "template|material",
      "item_id": "canonical id",
      "source_refs": ["template_library", "material_group_key"],
      "discard_reason_codes": ["redundancy", "policy_block"],
      "counterfactual_notes": "optional narrative on what would make it selectable"
    }
  ],
  "reasons_catalog": [
    {
      "reason_code": "relevance_high|conflict_fit|beat_coverage|world_consistency|character_alignment|redundancy|low_confidence|policy_block",
      "description": "short definition",
      "evidence_links": ["inputs|scoring_factors|selected_items|discarded_items|ranking_trace_ref"]
    }
  ],
  "metadata": {
    "deterministic_ordering": "selected/discarded/reasons/factors sorted per rules below",
    "producer": "orchestrator_service",
    "iteration": 0
  }
}
```
- `reasons_catalog.reason_code` enum (fixed): `relevance_high`, `conflict_fit`, `beat_coverage`, `world_consistency`, `character_alignment`, `redundancy`, `low_confidence`, `policy_block`. These codes appear inside `reasons[]` and `discard_reason_codes[]` and MUST NOT be extended without a spec update.
- `score_breakdown` MUST only mirror or point to existing NS-RAG-012 values (e.g., a pointer to `ranking_trace_ref.doc_id.score_after.hybrid`) and SHALL NOT introduce new subfields.
- `material_groups_summary` uses NS-RAG-018 group keys only; no renames or new keys are allowed.

## Relationship to NS-RAG-012 Trace
- Decision trace MUST carry `ranking_trace_ref` pointing to the authoritative NS-RAG-012 search/ranking trace id or location; no NS-RAG-012 fields may be duplicated or renamed here.
- Selected/discarded items SHOULD reference the corresponding NS-RAG-012 candidate identifiers (doc_id/template_id) for UI join; Debug Panel performs joins by following `ranking_trace_ref`.
- Ranking calculations remain unchanged; decision trace is documentation of how orchestrator consumed existing ranking/material signals.

## Consumption Contract
- **Debug Panel**: Renders `selected_items` vs `discarded_items` with `reason_code` and may deep-link into `ranking_trace_ref` for score details; no schema changes to NS-RAG-012 are implied.
- **Evaluator Preview**: Uses decision trace as explain context (reason codes, evidence_refs) only; evaluator scoring pipelines remain unchanged and rely on evaluator_context schemas.
- **UI (non-normative)**: Suggested order: selected first (orchestrator final order), discarded collapsible by reason_code grouping, reasons grouped by scoring_factors; this guidance is advisory only.

## Determinism & Ordering Rules
- `selected_items` order: orchestrator final selection order; if tied, fall back to NS-RAG-012 ranking order via `ranking_trace_ref`.
- `discarded_items` order: deterministic by NS-RAG-012 ranking order; if absent, order by `item_id` lexicographically.
- `reasons` within an item: sort by the fixed priority order of `reasons_catalog` enum as listed above.
- `scoring_factors`: sorted lexicographically by `code`; stable across reruns.
- Map/dict serialization: keys sorted ascending; no random ordering or hash-dependent order.
- `trace_id` MUST be deterministic (composite of request_id + orchestrator_iteration + orchestrator_version) and SHALL NOT rely solely on timestamps/uuids.

## Degraded Mode
- Missing `ranking_trace_ref`: emit decision trace with reasons including `low_confidence` and `evidence_refs` noting `ranking_trace_ref:missing`; joins to NS-RAG-012 become optional.
- Missing materials/templates: `selected_items` MAY be empty; include a discarded entry or note using `low_confidence`/`redundancy` to explain the absence.
- Missing `scoring_factors`: allow empty list but still include minimal reasons (e.g., `policy_block`, `low_confidence`) referencing available inputs.
- Missing material groups: keep `material_groups_summary` entries empty but present for all NS-RAG-018 group keys.

## Requirements & Scenarios

### Requirement: DecisionTrace-Explain-Selected
Selected items MUST include at least one `reason_code` and evidence that ties back to ranking/material inputs so Debug Panel can answer “why selected”.

#### Scenario: Selected template explains relevance
- **GIVEN** Orchestrator v3 selects a template after NS-RAG-012 ranking
- **WHEN** the decision trace is emitted for Debug Panel
- **THEN** the selected template entry SHALL include `reasons` with `reason_code=relevance_high` (or similar) and `evidence_refs` pointing to `ranking_trace_ref` and `material_groups_summary`

### Requirement: DecisionTrace-Explain-Discarded
Discarded items MUST include `discard_reason_codes` so consumers can answer “why discarded” without inspecting implementation code.

#### Scenario: Discarded due to policy and redundancy
- **GIVEN** a candidate material conflicts with policy and duplicates prior_events (NS-RAG-018 group)
- **WHEN** it is excluded by the orchestrator
- **THEN** its discarded entry SHALL list `discard_reason_codes` including `policy_block` and `redundancy`, with `source_refs`/`material_groups_summary` evidence for Debug Panel

### Requirement: DecisionTrace-RankingTrace-Reference
Decision trace SHALL only reference NS-RAG-012 via `ranking_trace_ref` and MUST NOT redefine or copy NS-RAG-012 fields.

#### Scenario: Trace joins without duplication
- **GIVEN** NS-RAG-012 ranking_movement trace exists for the request
- **WHEN** the decision trace is produced
- **THEN** it SHALL include `ranking_trace_ref` pointing to that trace id, avoid embedding `rank_before/after` fields, and rely on Debug Panel joining via the reference

### Requirement: DecisionTrace-Deterministic-Ordering
Decision traces MUST be deterministic: identical inputs yield identical ordering of items, reasons, and factors.

#### Scenario: Stable ordering across reruns
- **GIVEN** the same author intent, material groups, and NS-RAG-012 ranking trace
- **WHEN** two orchestration runs emit decision traces
- **THEN** `trace_id`, `selected_items` order, `discarded_items` order, and reason ordering SHALL match exactly, using `ranking_trace_ref` order to break ties

### Requirement: DecisionTrace-Consumer-Compatibility
Decision trace MUST be consumable by Debug Panel and Evaluator Preview without changing NS-RAG-012 or evaluator_context schemas.

#### Scenario: Debug Panel joins ranking trace
- **GIVEN** Debug Panel renders orchestrator decisions next to NS-RAG-012 ranking data
- **WHEN** it reads the decision trace
- **THEN** it SHALL resolve `ranking_trace_ref` to show scores, list selected vs discarded with `reason_code`, and Evaluator Preview MAY display the same reasons as context without altering evaluator scoring

## Delta v1 — Decision Trace Attachment Slot (SSOT)

### Authorized Attachment Slot (Frozen)
- decision_trace MUST be attached only to `orchestrator_context.decision_trace` in the orchestration response shape (single SSOT path; no alternates).
- If `orchestrator_context.decision_trace` does not exist in the current response shape, NS-RAG-019-Impl MUST STOP and a separate schema delta is required before emitting decision_trace.

### Attachment Rules (Hard Constraints)
- decision_trace MUST be attached ONLY at `orchestrator_context.decision_trace`.
- decision_trace MUST NOT be attached under `iteration.inputs` (explicitly forbidden).
- decision_trace MUST NOT be attached at any other path; no fallback slot or secondary location is permitted.
- When trace is disabled, the response MUST NOT change: no new fields, empty objects, or null placeholders are emitted.
- When trace is enabled, decision_trace appears only at `orchestrator_context.decision_trace` and nowhere else in the response.

### Minimal Container Semantics (Frozen)
- decision_trace is read-only explainability metadata; downstream consumers MUST NOT mutate it.
- decision_trace MUST NOT influence ranking, scoring, selection, or ordering decisions; it is observational only.
- Determinism: ordering and keys inside `orchestrator_context.decision_trace` MUST be stable across runs; IDs/keys are stable; timestamps/uuids inside decision_trace are NOT allowed (unless a separate schema delta explicitly adds a deterministic clock injection rule).
- decision_trace MUST serialize deterministically (sorted maps/arrays per existing ordering rules); no randomization.

### Requirements + Scenarios (Delta v1)

#### Scenario: Trace enabled attaches only at orchestrator_context.decision_trace
- **GIVEN** decision trace emission is enabled for NS-RAG-019
- **WHEN** the orchestrator returns the response
- **THEN** the decision_trace SHALL be present only at `orchestrator_context.decision_trace` and absent from all other paths

#### Scenario: Trace disabled yields unchanged response
- **GIVEN** decision trace emission is disabled
- **WHEN** the orchestrator returns the response
- **THEN** the response shape SHALL remain unchanged with no new empty/null fields, including no `orchestrator_context.decision_trace`

#### Scenario: Attachment elsewhere is rejected
- **GIVEN** an attempt to attach decision_trace under `iteration.inputs` or any path other than `orchestrator_context.decision_trace`
- **WHEN** NS-RAG-019-Impl validates the response
- **THEN** the attachment is forbidden; the operation MUST be blocked until corrected

#### Scenario: Missing authorized slot forces stop
- **GIVEN** the current response shape lacks `orchestrator_context.decision_trace`
- **WHEN** NS-RAG-019-Impl prepares to emit decision_trace
- **THEN** it MUST STOP and require a separate schema delta before emitting any decision_trace payload

#### Scenario: Deterministic decision_trace container
- **GIVEN** decision_trace is present at `orchestrator_context.decision_trace`
- **WHEN** the same inputs are replayed
- **THEN** ordering and IDs inside decision_trace SHALL remain stable, and no timestamps/uuids SHALL appear that would break determinism
