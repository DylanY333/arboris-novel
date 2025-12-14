# Scenario History Specification v1

## Purpose
- Define Scenario History as the canonical, read-only single source of truth (SSOT) for referencing previously emitted StoryEngine scenes across projects, novels, and chapters.
- Clarify that Scenario History only carries pointers to existing SSOT payloads (`payload_v3`, `orchestrator_context`, `evaluator_context`) so downstream reviewers can audit lineage without duplicating or mutating data.

## Non-Goals
- Scenario History does NOT introduce revision, rollback, storage, cache, or merge behaviors; any persistence or diffing strategy remains out of scope.
- No schema/API/data-structure changes are defined here; the spec only names existing fields that entries may reference verbatim.
- UI surfaces, writer workflows, or evaluator automation triggered by History reads are expressly excluded.

## Canonical Data Sources (Reference-Only)
- `payload_v3` snapshot (StoryEngine Glue Spec) remains the authoritative carrier for template_context, toon_scene_structure, pattern_feature_context, orchestrator_context, and evaluator_context; Scenario History only points to immutable snapshots already emitted.
- `orchestrator_context.decision_trace` (Orchestrator Trace Explain Spec) is the only allowable trace reference; Scenario History MUST never alias, relocate, or copy the trace payload.
- `evaluator_context.scene_scores.{hook_strength, pacing_tightness, conflict_intensity, emotional_curve, clarity_coherence}` (Evaluator v1 Spec) provide the only evaluator data that Scenario History can reference; reads are strictly pass-through.
- Ordering metadata comes from the upstream payload (e.g., `request_id`, upstream timestamps) so Scenario History never fabricates sequencing fields.

## Minimal History Entry Fields (Verbatim)

### Identity References
- `project_id`
- `novel_id`
- `chapter_id`
- `scene_type`
- `request_id`

### Content References (read-only)
- `payload_v3` snapshot reference: immutable pointer or hash to the exact payload blob emitted during generation; Scenario History MUST NOT subset or reserialize it.
- `orchestrator_context.decision_trace`: optional pointer into the same snapshot; when missing upstream it remains absent in History.
- `evaluator_context.scene_scores.{hook_strength, pacing_tightness, conflict_intensity, emotional_curve, clarity_coherence}` references copied by pointer only; Scenario History forbids additional evaluator dimensions.
- No other identifiers or payload fragments may be added; the fields listed above fully define the minimal entry.

## Relationship to StoryEngine Payload & Orchestrator
- Scenario History derives every value from an existing `payload_v3` snapshot and therefore inherits whatever provenance, ordering, and retention policies StoryEngine already enforces.
- Entries never create new carriers or alternate paths for `payload_v3` or `orchestrator_context`; they only store references to the canonical SSOT path locations defined in StoryEngine Glue and Orchestrator Trace specs.
- Consumers resolving Scenario History must dereference the canonical payload to read template beats, material context, or evaluator metrics; no derived summaries or caches are available through this spec.
- Because Scenario History is read-only, any mechanism that attempts to write back to StoryEngine, Orchestrator, or Evaluator through this interface is non-compliant and requires a separate architect change.

## ADDED Requirements

### Requirement: Scenario-History-SSOT-Source
Scenario History MUST treat `payload_v3` snapshots and the associated `orchestrator_context`/`evaluator_context` slots as the only authoritative data sources, referencing them verbatim without schema overlays or renamed fields.

#### Scenario: Entry resolves to canonical payload snapshot
- **WHEN** a consumer reads a Scenario History entry for a scene
- **THEN** the entry SHALL provide identifiers plus a pointer to the exact `payload_v3` snapshot (and optional `orchestrator_context.decision_trace`), requiring the consumer to dereference the canonical payload without any intermediate carrier

### Requirement: Scenario-History-Read-Only
Scenario History MUST remain read-only, exposing references for lineage inspection without enabling writes, rollbacks, or patched payload variants.

#### Scenario: Consumer cannot persist or mutate payload via history
- **WHEN** a reviewer traverses Scenario History to inspect a prior chapter
- **THEN** the spec SHALL forbid the reviewer from editing or persisting a modified payload through the history layer; any attempted write requires a separate workflow outside this spec

### Requirement: Scenario-History-No-New-Carriers
Scenario History MUST NOT introduce new paths, slots, APIs, or carriers; it only catalogs existing canonical field names (`project_id`, `novel_id`, `chapter_id`, `scene_type`, `request_id`, `payload_v3`, `orchestrator_context.decision_trace`, `evaluator_context.scene_scores.*`).

#### Scenario: Entry stored without alternate paths
- **WHEN** a new scene entry is added to Scenario History
- **THEN** it SHALL record only the allowed identifiers and references listed in this spec, refusing to add custom slots (e.g., rewritten evaluator summaries or duplicated payload blobs)

### Requirement: Scenario-History-Deterministic-Read
Scenario History MUST provide deterministic read semantics by deferring ordering and field meanings to the referenced SSOT payloads; consumers SHALL rely on upstream `request_id`/timestamp semantics and MUST not infer new ordering rules inside History.

#### Scenario: Reader follows upstream ordering metadata
- **WHEN** a consumer iterates over multiple Scenario History entries for a chapter
- **THEN** the consumer SHALL use the upstream `request_id` or payload timestamp embedded in each `payload_v3` snapshot to determine order, because Scenario History does not add sequencing metadata and only returns immutable references
