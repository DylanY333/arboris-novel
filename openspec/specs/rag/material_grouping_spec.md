# Material Grouping Specification v1 (NS-RAG-018)

## Purpose
- Define a read-only, deterministic Material Package that groups existing payload_v3 content from Orchestrator v3 into human-consumable sets for StoryEngine and WritingDesk.
- Align grouping keys and contracts with NS-RAG-015 (Orchestrator v3) and NS-WF-003 (Payload v3) without changing payload_v3 schemas or Orchestrator behavior.
- Provide a single source of truth (SSOT) contract that StoryEngine/WritingDesk can render, audit, and test without introducing new slots or generation rules.

## Scope
- Covers how Orchestrator v3 outputs and payload_v3 fields are organized into Material Groups for downstream consumption.
- Applies to view/read-only packaging only; no algorithms, ranking, or UI logic are defined here.
- Interfaces with StoryEngine/WritingDesk and Evaluator/Debug trace consumers but does not modify their schemas.

## Non-Goals
- No new payload_v3 fields or renames; group keys MUST mirror existing payload_v3 context slots.
- No changes to Orchestrator v3 selection/ranking logic or evaluator scoring.
- No prescriptive UI behavior beyond explicitly marked non-normative ordering guidance.

## Terminology
- **Material Group**: A typed collection that wraps an existing payload_v3 context slot (or its direct derivative) under a canonical key for display/consumption.
- **Material Package**: Deterministic dict containing all canonical Material Groups; treated as SSOT for StoryEngine/WritingDesk rendering.
- **SSOT**: The authoritative, read-only contract for grouping; it organizes data but does not generate or mutate it.

## Canonical Material Groups (payload_v3 aligned)
- **template_context**: Selected template snapshot and candidate metadata aligned to payload_v3.template_context and orchestrator_context.template_candidates.
- **character_context**: Character set from payload_v3.character_context, including persona, goals/conflicts, relationships, and provenance.
- **worldbook_context**: Worldbook slice from payload_v3.worldbook_context (entities/relations/tags/scope/selection_reason/source_refs).
- **prior_events**: Historical scene/event summaries already present in payload_v3 (e.g., StoryEngine history or orchestrator_context iterations); no new slot name is introduced.
- **constraints**: Existing guardrails/rules/style constraints provided in payload_v3 (system/author constraints, template/library rules, worldbook hints); purely bundled, not reshaped.

## Group Contracts (read-only, minimal fields)
- Shared invariants: JSON-serializable, deterministic ordering (lists preserve upstream order; maps key-sorted at serialization), and consumers MUST NOT mutate.
- **template_context**: Uses payload_v3.template_context fields (`template_id`, `scene_type`, `beats[]`, `emotional_valence`, `pattern_features[]`, `quality_score`, `source_refs[]`, `selection_reason`) and may include orchestrator_context.template_candidates ordering metadata. No new keys.
- **character_context**: Uses payload_v3.character_context (`characters[]` with ids/names/persona/goals/conflicts/relationships), `patch_version`, `updated_at`, `source_refs`, `selection_reason` when present. List order preserved as provided.
- **worldbook_context**: Uses payload_v3.worldbook_context (`entities[]`, `relations`/`relation_graph`, `tags/template_tags`, `scope`, `selection_reason`, `source_refs`, `budget`). No reshaping.
- **prior_events**: Ordered list of prior scene summaries/excerpts already provided in payload_v3 history/orchestrator_context iterations; each item retains existing fields such as `event_id`, `summary/snippet`, `source_refs`, `timestamp` when present.
- **constraints**: Aggregates existing constraint-bearing fields already present in the payload (e.g., safety/system soul guardrails, style/tone requirements, template/worldbook eligibility rules). Represented as ordered strings or key/value maps exactly as provided; no synthesis or renaming.

## Sources (per group, no extraction algorithm defined)
- **template_context**: Template Library / Template Lifecycle outputs; Orchestrator v3 selection traces (required).
- **character_context**: Character service/patch glue outputs (optional but preferred; required when characters are in scene scope).
- **worldbook_context**: Worldbook slice from Worldbook RAG/Universe Pack (optional; required when world scope is declared).
- **prior_events**: StoryEngine history/scene summaries and orchestrator_context iterations/history (optional; include when available).
- **constraints**: System/author constraints from request, CE-derived rules, template eligibility rules, and worldbook hints (optional; include when present).

## Consumption Contract (StoryEngine / WritingDesk)
- StoryEngine consumes the Material Package by mapping each group back to the same-name payload_v3 slots; no additional transforms or schema changes are permitted.
- WritingDesk reads the Material Package as read-only; consumers MUST avoid mutating groups and instead surface actionable warnings/notes via existing channels.
- **Non-normative guidance**: When rendering, suggested order is `template_context` → `character_context` → `worldbook_context` → `prior_events` → `constraints`; UI MAY collapse/expand as needed but MUST NOT assume groups are mutable.

## Evaluator / Debug Trace Integration (interface only)
- Evaluator/debug tools MAY read `constraints`, `prior_events`, and `template_context` to contextualize scores, but SHALL reference existing evaluator_context or orchestrator_context traces; no new trace schema is introduced.
- Grouping provides stable keys for trace viewers; evaluators remain authoritative for scoring logic and schema.

## Degraded / Missing-data Policy
- All canonical group keys MUST exist in the Material Package even when empty; use empty list/object while preserving deterministic ordering rules.
- When upstream payload_v3 provides degraded markers/warnings, reuse them; do NOT add new degradation fields.
- Missing template_context: keep key with empty collections; continue exposing character/worldbook/prior_events/constraints if available.
- Missing worldbook_context or character_context: keep empty groups without retries or speculative fill.
- Missing prior_events or constraints: emit empty lists; no auto-completion or hallucinated content.

## Requirements & Scenarios

### Requirement: MaterialGroups-Canonical-Completeness
All canonical group keys (`template_context`, `character_context`, `worldbook_context`, `prior_events`, `constraints`) MUST be present in every Material Package, even when empty.

#### Scenario: Keys present when data missing
- **GIVEN** payload_v3 lacks worldbook_context and constraints for a scene
- **WHEN** the Material Package is emitted
- **THEN** `worldbook_context` and `constraints` keys SHALL appear with empty collections while other groups carry their available data

### Requirement: MaterialGroups-PayloadV3-Alignment
Material Groups SHALL map directly to existing payload_v3 slots without introducing new slot names or reshaping field names.

#### Scenario: Direct mapping to payload
- **WHEN** StoryEngine reads the Material Package
- **THEN** it SHALL bind `template_context`, `character_context`, `worldbook_context`, `prior_events`, and `constraints` back to the identically named payload_v3 fields with no additional schema required

### Requirement: MaterialGroups-ReadOnly
Consumers MUST treat the Material Package as read-only; mutation attempts are an error and SHALL not alter underlying payload_v3 data.

#### Scenario: Consumer attempts mutation
- **WHEN** a WritingDesk widget attempts to edit a character field inside `character_context`
- **THEN** the change SHALL be rejected or applied to a separate write pipeline, leaving the Material Package unmodified

### Requirement: MaterialGroups-Degraded-Resilience
Degraded or missing upstream data SHALL not crash consumers; groups remain present with empty arrays/objects and reuse existing warning channels when available.

#### Scenario: Template missing but history present
- **GIVEN** Orchestrator v3 returns payload_v3 without template_context but with prior_events and character_context
- **WHEN** the Material Package is produced
- **THEN** `template_context` is an empty group with any existing warning, and `prior_events`/`character_context` remain populated for consumption without errors

### Requirement: MaterialGroups-StoryEngine-Consumption
StoryEngine MUST be able to consume the Material Package directly, mapping each group to payload_v3 usage defined in NS-WF-003 and NS-RAG-015 without additional transforms.

#### Scenario: StoryEngine maps groups to generation
- **WHEN** StoryEngine prepares generation using a Material Package
- **THEN** it SHALL inject `template_context` into prompt assembly, apply `character_context`/`worldbook_context` to persona/world grounding, feed `prior_events` into recurrence memory, and pass `constraints` to the guardrail layer, all without changing payload_v3 schema

### Requirement: MaterialGroups-Evaluator-Trace-Boundary
Evaluator/Debug tooling MAY reference Material Groups for context but MUST rely on existing evaluator_context/orchestrator_context schemas for scoring and trace storage.

#### Scenario: Debug viewer renders constraints
- **WHEN** a debug trace viewer displays evaluator output
- **THEN** it SHALL use the `constraints` and `template_context` groups as read-only context while continuing to read scores/violations from evaluator_context without adding new trace fields

## Appendix: Delta — Material Groups SSOT Contract (NS-RAG-018)

This appendix is additive and clarifies the SSOT boundaries for NS-RAG-018 without introducing new payload_v3 fields or Orchestrator/StoryEngine behavior changes.

### Purpose & Boundary (SSOT)
- Material Groups remain a read-only, deterministic wrapper around existing payload_v3 context slots; they organize data but never generate, synthesize, or mutate it.
- The Material Package is the SSOT for StoryEngine/WritingDesk display and evaluator/debug context; upstream systems stay authoritative for scoring, selection, and schema.

### Canonical Groups (payload_v3 aligned)
- `template_context` — wraps payload_v3.template_context and orchestrator_context.template_candidates metadata.
- `character_context` — wraps payload_v3.character_context personas/goals/relationships with existing provenance (`source_refs`, `selection_reason`, timestamps).
- `worldbook_context` — wraps payload_v3.worldbook_context entities/relations/tags/scope/budget with existing provenance.
- `prior_events` — wraps payload_v3 history/orchestrator_context iterations (scene/event summaries) without renaming fields.
- `constraints` — wraps existing constraint-bearing payload fields (system/author/eligibility/style guardrails) exactly as provided.

### Minimal Read-only Contracts (no new schema)
- Each group exposes only the fields already described in payload_v3 or orchestrator_context; lists preserve upstream order and maps serialize deterministically.
- Consumers MUST treat groups as immutable; edits flow through existing write pipelines, not through the Material Package.

### Data Sources Mapping (descriptive)
- Templates/Patterns → `template_context`
- Character glue/patch outputs → `character_context`
- Worldbook slice/Universe Pack → `worldbook_context`
- StoryEngine history and orchestrator_context iterations → `prior_events`
- System/author/template/worldbook guardrails → `constraints`

### Non-normative Display Ordering
- **Non-normative**: Suggested render order remains `template_context` → `character_context` → `worldbook_context` → `prior_events` → `constraints`; UIs MAY rearrange for UX but SHALL keep groups read-only.

### Evaluator / Debug Trace Relationship (interface only)
- Evaluator/debug tools MAY read groups as context anchors but SHALL persist scores/violations using existing evaluator_context/orchestrator_context trace schemas; no new trace fields are added.

### Degraded / Missing-data Policy (reaffirmed)
- All canonical keys MUST be present even when empty; no speculative fill or hallucinated content is allowed. Empty collections reuse upstream warnings/markers when available.

### Delta Requirements (GIVEN/WHEN/THEN)

### Requirement: MaterialGroups-SSOT-Boundary-Delta
Material Groups SHALL act solely as a read-only SSOT wrapper over payload_v3 context slots and SHALL NOT introduce new keys or mutations.

#### Scenario: Boundary enforced on packaging
- **GIVEN** Orchestrator v3 emits payload_v3 with only existing context slots
- **WHEN** the Material Package is constructed for StoryEngine/WritingDesk
- **THEN** it SHALL include only the canonical group keys with upstream data intact and immutable

### Requirement: MaterialGroups-Canonical-List-Delta
The canonical groups list SHALL remain `template_context`, `character_context`, `worldbook_context`, `prior_events`, and `constraints`, aligned 1:1 to payload_v3 slot names.

#### Scenario: Canonical groups fixed even when sparse
- **GIVEN** payload_v3 provides only template_context and constraints
- **WHEN** the Material Package is emitted
- **THEN** all five canonical keys SHALL appear, with `character_context`, `worldbook_context`, and `prior_events` present as empty collections rather than omitted or renamed

### Requirement: MaterialGroups-Data-Source-Traceability-Delta
Each group SHALL retain provenance/source_refs from its upstream data source without adding new schema fields.

#### Scenario: Provenance flows without schema changes
- **GIVEN** template_context and worldbook_context include existing `source_refs` and `selection_reason`
- **WHEN** they are wrapped into the Material Package
- **THEN** those provenance fields SHALL remain intact and no additional tracing fields are added or renamed

### Requirement: MaterialGroups-Display-Order-NonNormative-Delta
Display ordering guidance is advisory only and SHALL NOT change data semantics or require UI compliance.

#### Scenario: UI chooses alternative order
- **GIVEN** a WritingDesk view opts to show `constraints` before `prior_events`
- **WHEN** it renders the Material Package
- **THEN** the package remains valid and unmodified because ordering is non-normative and groups stay read-only

### Requirement: MaterialGroups-Evaluator-Interface-Only-Delta
Evaluator/debug tooling MAY use Material Groups for context anchoring but MUST persist scoring and trace data in existing evaluator_context/orchestrator_context schemas.

#### Scenario: Evaluator reads without extending schema
- **GIVEN** an evaluator run references `constraints` to explain a violation
- **WHEN** it records the result
- **THEN** it SHALL write to evaluator_context using the current schema while using Material Groups only as read-only context (no new trace fields)

### Requirement: MaterialGroups-Degraded-Key-Presence-Delta
Material Groups SHALL expose canonical keys even when data is missing or degraded, never inventing replacements.

#### Scenario: Missing worldbook slice handled
- **GIVEN** payload_v3 lacks `worldbook_context` for a scene
- **WHEN** the Material Package is produced
- **THEN** `worldbook_context` SHALL exist as an empty, deterministic group, and no speculative entities or relations are synthesized

## Delta v1 — Unknown Handling & Item Field Contract

### Unknown Handling (Frozen)
- Strategy is frozen to **IGNORE (drop) + emit warning**. Unknown Material types/sources MUST be dropped; no new group keys SHALL be created.
- Warnings MUST be recorded as report-only notes in the existing Material Package metadata/warning area (no new top-level keys). Minimal contents: reason string (`unknown material dropped`), original slot/type label, upstream source hint if available. Reuse the same warning/degraded marker container already referenced in this spec.
- Alternatives are not allowed: routing to `other` or fail-fast behavior is prohibited for NS-RAG-018.

### Item-level Minimum Contract (Frozen)
- Optional fields MAY be passed through unchanged. Grouping MUST NOT add/derive/normalize/rename fields and MUST NOT synthesize empty/default values.
- `template_context`: REQUIRED `template_id`; REQUIRED pass-through `source_refs` when upstream provides them; OPTIONAL pass-through `scene_type`, `beats[]`, `emotional_valence`, `pattern_features[]`, `quality_score`, `selection_reason`, template candidate ordering metadata. No summary/text field is required beyond upstream content.
- `character_context`: REQUIRED `character_id`; OPTIONAL pass-through `name`, `persona`, `goals`, `conflicts`, `relationships`, `source_refs`, `selection_reason`, `patch_version`, `updated_at`. Persona/summary text is not required to exist but MUST be passed through when present.
- `worldbook_context`: REQUIRED `entity_id` per entity; OPTIONAL pass-through `name/title`, `summary/description` if present, `relations`/`relation_graph`, `tags`/`template_tags`, `scope`, `budget`, `selection_reason`, `source_refs`. No normalization or synthesis of missing provenance is allowed.
- `prior_events`: REQUIRED `event_id` and REQUIRED text content (`summary` or `snippet` as supplied). OPTIONAL pass-through `source_refs`, `timestamp`, other history metadata; no renames.
- `constraints`: REQUIRED `constraint_id` per constraint item and REQUIRED rule text/content exactly as provided (string or key/value map). OPTIONAL pass-through `source_refs`, `selection_reason`, classification tags; no reshaping.

### Requirements & Scenarios (Delta v1)

### Requirement: UnknownHandling-Drop-WithWarning
Unknown Material types/sources SHALL be dropped and SHALL emit a warning note without introducing new group keys.

#### Scenario: Unknown group dropped with warning note
- **GIVEN** packaging receives a context blob labeled `experimental_context` not defined in the canonical groups
- **WHEN** the Material Package is produced
- **THEN** `experimental_context` is omitted, and a warning note in the existing metadata/warning container records the drop with the original label and reason

### Requirement: TemplateContext-Minimum-Fields-Frozen
`template_context` items MUST carry `template_id` and preserve provenance without synthesis.

#### Scenario: Template missing template_id is not fabricated
- **GIVEN** a template snapshot arrives without `template_id` but with beats and selection_reason
- **WHEN** grouping packages `template_context`
- **THEN** it SHALL NOT invent a `template_id`; the item is skipped or marked per upstream warning channel, while other templates with valid ids remain ordered

### Requirement: Worldbook-PriorEvents-Minimum-Fields
`worldbook_context` entities SHALL expose `entity_id` and `prior_events` SHALL expose `event_id` plus text content; provenance is pass-through only.

#### Scenario: Prior event missing summary is rejected without schema change
- **GIVEN** a prior event carries `event_id` but no `summary/snippet`
- **WHEN** grouping processes `prior_events`
- **THEN** it SHALL NOT fabricate text; the item is either omitted with a warning note or kept empty per upstream degraded markers, while ordering of remaining events is preserved

### Requirement: Degraded-Groups-Stay-Present
Canonical group keys stay present even when items are dropped or missing data, following the existing degraded/missing-data policy.

#### Scenario: Empty group after unknowns dropped
- **GIVEN** all unknown context blobs are dropped and no valid `worldbook_context` items remain
- **WHEN** the Material Package is emitted
- **THEN** `worldbook_context` still appears as an empty deterministic group, and warnings are confined to metadata without new keys

### Requirement: Deterministic-Ordering-Frozen
Deterministic ordering SHALL be preserved for group keys and items after applying unknown-drop and required-field enforcement.

#### Scenario: Ordering intact after filtering
- **GIVEN** template candidates arrive in a specific upstream order and one candidate lacks `template_id`
- **WHEN** grouping enforces minimum fields
- **THEN** the remaining templates keep the original order, and group key ordering remains canonical without resorting or rekeying

### Requirement: No-Reshape-No-New-Keys
Grouping SHALL only package upstream fields; it SHALL NOT reshape, rename, or add new keys while enforcing the frozen item contract.

#### Scenario: Provenance fields passed through unchanged
- **GIVEN** `worldbook_context` includes `selection_reason` and `source_refs`
- **WHEN** grouping packages the Material Package
- **THEN** those fields are passed through verbatim with no renamed variants, and no additional provenance keys are added

## Delta v2 — Warnings Carrier + prior_events Stable ID

### Scope
- Freeze the warnings SSOT to `orchestrator_context.warnings[]` only and block any schema drift (no new metadata fields); NS-RAG-018-Impl-Redo MUST halt if this path is absent.
- Freeze `prior_events` stable ids to `event_id` only (align with NS-RAG-016); missing `event_id` leads to ignore + warning via `orchestrator_context.warnings[]` (no fail-fast, no synthetic ids); `scene_id` is forbidden.

### Requirements & Scenarios (Delta v2)

### Requirement: MaterialGroups-Warnings-Carrier-Frozen
The warnings SSOT is `orchestrator_context.warnings[]` ONLY. Implementations MUST read and write warnings exclusively at this path and MUST NOT use `orchestrator_context.trace_warnings[]`, `groups[*].warnings[]`, `metadata.*`, or any other path. If `orchestrator_context.warnings[]` does not exist in the current Orchestrator v3 response shape, NS-RAG-018-Impl MUST STOP; no alternate carriers or new fields are permitted.

#### Scenario: Carrier absent forces stop
- **GIVEN** the current response shape lacks `orchestrator_context.warnings[]`
- **WHEN** Material Grouping would emit warnings
- **THEN** NS-RAG-018-Impl SHALL STOP and MUST NOT add `metadata.warnings` or any new field; implementation is blocked until `orchestrator_context.warnings[]` exists

### Requirement: MaterialGroups-Warning-Item-Minimum-Contract
When `orchestrator_context.warnings[]` exists, each warning record SHALL use only existing string-capable fields `code`, `message`, `group`, and `item_id`. `severity` MAY be present only if the carrier already defines a compatible enum; no new enum values or schema may be invented.

#### Scenario: Warning emitted without schema drift
- **GIVEN** a warning must be emitted via `orchestrator_context.warnings[]`
- **WHEN** Material Grouping writes the warning
- **THEN** it SHALL include `code`, `message`, `group`, and `item_id` (plus `severity` only if already defined) and SHALL NOT add new keys or enums

### Requirement: PriorEvents-StableId-EventId-Only
`prior_events` stable identifiers SHALL be the upstream `event_id` only; `scene_id` is explicitly prohibited and SHALL NOT be promoted or substituted. Items missing `event_id` SHALL be treated as missing stable ids and drive ignore + warning via `orchestrator_context.warnings[]` (subject to the carrier-availability rule).

#### Scenario: scene_id present but ignored
- **GIVEN** a prior_event item contains `scene_id` but no `event_id`
- **WHEN** Material Grouping evaluates stable ids
- **THEN** it SHALL treat the item as missing a stable id (per the missing-id rule), ignore it for grouping, and emit a warning to `orchestrator_context.warnings[]`; NS-RAG-018-Impl MUST STOP if that carrier is absent

### Requirement: PriorEvents-Missing-EventId-Ignore-With-Warning
If upstream `event_id` is missing, the prior_event item SHALL be ignored/dropped without synthesizing an id, fail-fast MUST NOT occur, and a warning SHALL be emitted via `orchestrator_context.warnings[]`; if that carrier path is absent, NS-RAG-018-Impl MUST STOP per MaterialGroups-Warnings-Carrier-Frozen.

#### Scenario: Missing event_id dropped with warning
- **GIVEN** a prior_event lacks `event_id` but includes text content
- **WHEN** Material Grouping processes `prior_events`
- **THEN** it SHALL drop the item, emit a warning through `orchestrator_context.warnings[]` (or STOP if that carrier is absent), and continue processing remaining events without failing the pipeline

## Delta v2.1 — Warning Carrier Path (Verbatim)

RagAuthorSceneV3Response (`backend/app/schemas/rag_author.py`) currently exposes `orchestrator_context` with `rag_hits`, `query_plan`, `template_candidates`, `groups`, `iterations`, `intent`, `evaluator_context`, `pattern_fit`, and `decision_trace`; it DOES NOT expose `orchestrator_context.warnings`, `orchestrator_context.trace_warnings`, or `orchestrator_context.notes`. NS-RAG-018-Impl remains blocked until a schema delta adds the carrier below.

### Warnings Carrier Status (STOP-only)
- RagAuthorSceneV3Response currently lacks any warnings carrier fields: `orchestrator_context.warnings`, `orchestrator_context.trace_warnings`, and `orchestrator_context.notes` are all absent.
- Because no carrier exists, NS-RAG-018-Impl MUST STOP if Material Grouping would emit warnings; no warnings may be written to any path (`metadata.*`, top-level, or otherwise).
- A separate SchemaDelta is required to introduce an actual warnings carrier; only after that can a future delta freeze the SSOT path.

### Canonical Warning Payload (informational only)
- Minimal warning item keys for a future carrier: `code` (string), `message` (string), `group_key` (string), `item_id` (string), `hint` (string, optional).
- `severity` MUST NOT be added because no severity enum exists in the repo.
- This payload shape MUST NOT be emitted until a schema delta introduces a real carrier, and MUST NOT be used to justify adding `metadata.*`, new top-level fields, or any extra keys.

### Requirements & Scenarios (Delta v2.1)

### Requirement: MaterialGroups-Warnings-SSOT-Enforced-v21
RagAuthorSceneV3Response lacks any warnings carrier (`orchestrator_context.warnings`, `orchestrator_context.trace_warnings`, `orchestrator_context.notes`). NS-RAG-018-Impl MUST STOP whenever Material Grouping would emit warnings and SHALL NOT attach warnings to any path (including `metadata.*`, top-level, or group-level fields) until a schema delta introduces a carrier.

#### Scenario: Carrier absent forces stop
- **GIVEN** the warnings carrier fields are absent in RagAuthorSceneV3Response
- **WHEN** Material Grouping would emit a warning
- **THEN** NS-RAG-018-Impl MUST STOP and MUST NOT attach warnings to `metadata.*`, top-level fields, or any other location

### Requirement: MaterialGroups-Unknown-Type-Warning-v21
Unknown material types/sources SHALL be ignored, and because no warnings carrier exists, encountering them MUST trigger STOP instead of emitting a warning anywhere.

#### Scenario: Unknown material triggers stop
- **GIVEN** an unknown material type or source is encountered
- **WHEN** grouping processes materials
- **THEN** the item is ignored and the implementation MUST STOP rather than emitting or attaching warnings to any path

### Requirement: MaterialGroups-PriorEvents-Missing-EventId-v21
prior_events entries missing `event_id` SHALL be ignored/dropped; because no warnings carrier exists, this condition MUST trigger STOP rather than emitting a warning anywhere.

#### Scenario: prior_event without event_id triggers stop
- **GIVEN** a prior_event arrives without `event_id`
- **WHEN** grouping evaluates prior_events
- **THEN** the item is ignored and NS-RAG-018-Impl MUST STOP without emitting warnings to any carrier or metadata field

### Requirement: MaterialGroups-Schema-Safety-v21
Material Grouping SHALL NOT introduce new top-level keys or `metadata.*` warning fields; with no carrier present, warnings SHALL NOT be emitted and any warning-triggering condition MUST STOP without altering the schema.

#### Scenario: Schema preserved when stop occurs
- **GIVEN** Material Grouping encounters a condition that would produce warnings
- **WHEN** the warnings carrier is absent
- **THEN** the implementation MUST STOP and the response MUST NOT include new top-level or `metadata.*` warning fields, preserving the existing schema

## Delta v3 — Warning Record Canonical Keys (SSOT Freeze)

- Resolves the `group` vs `group_key` conflict for warning records without altering any carrier path or adding schema. Carrier constraints from Delta v2/v2.1 remain in force.
- Canonical warning output key is frozen to `group_key`.
- Deprecated alias for legacy read-compatibility is `group` (input-only).
- Compatibility policy: Producers MUST emit `group_key` only; Consumers MAY accept legacy `group` as an alias for `group_key`; any normalization/output MUST write `group_key`; `group` is forbidden as an output key.
- Minimum warning record shape (no new schema introduced):
  - Required keys: `code`, `message`, `group_key`, `item_id`
  - Optional keys: `hint`, `severity` (if present, MUST be string pass-through; do not introduce or expand enums)
- No additional keys are allowed; extensions require a separate Spec Delta.

### Requirements & Scenarios (Delta v3)

### Requirement: WarningRecords-Canonical-Key-Frozen
Warning producers SHALL emit warning records using `group_key` as the sole canonical key.

#### Scenario: Producer outputs canonical key
- **GIVEN** a warning producer emits a warning
- **WHEN** the warning record is output
- **THEN** it MUST include `group_key` and MUST NOT emit `group` as an output field

### Requirement: WarningRecords-Legacy-Alias-Normalization
Legacy inputs using `group` MAY be consumed only for compatibility and MUST be normalized to `group_key` on any output.

#### Scenario: Legacy alias accepted then normalized
- **GIVEN** a legacy warning record arrives with `group` populated and `group_key` absent
- **WHEN** a consumer reads and then re-outputs the warning
- **THEN** it MAY accept `group` on read but MUST output `group_key` (with `group` omitted) after normalization

### Requirement: WarningRecords-Missing-GroupKey-Invalid
Warning records lacking `group_key` and without a legacy `group` alias SHALL be treated as invalid and dropped rather than synthesized.

#### Scenario: Missing canonical key triggers drop
- **GIVEN** a warning record is missing both `group_key` and legacy `group`
- **WHEN** validation occurs
- **THEN** the record SHALL be treated as invalid and dropped; no default key is invented

### Requirement: WarningRecords-Reviewer-Audit
Reviewers SHALL be able to confirm canonical key usage by inspecting outputs for `group_key` only.

#### Scenario: Reviewer sees canonical key only
- **GIVEN** a reviewer audits Material Grouping diffs
- **WHEN** they inspect warning records
- **THEN** outputs MUST consistently use `group_key` and MUST NOT contain `group` as an output key
