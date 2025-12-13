# Worldbook Provenance Tracking Spec v1 (Spec-only)

## 1. Purpose and Scope
- Define a normalized provenance block for WorldbookEntity v2 (character/location/faction/item/concept) so ingestion, normalization, and inspection surfaces share consistent traceability semantics.
- Provide a shared reference for Normalization Engine (NS-WB-010), Universe Pack Loader (NS-WB-011), and Debug View (NS-WB-012) without altering existing NS-WB-001 entity semantics or introducing implementation changes.
- Keep this document spec-only: no backend schema/API alterations are implied; provenance here is a conceptual contract for downstream alignment and auditability.

## 2. Provenance Schema (Conceptual)
- Provenance is a conceptual object attached to each WorldbookEntity v2; storage layout and APIs remain unchanged by this spec.
- Fields:
  - `normalization_source`: required enumerated value describing how the entity entered or was last rewritten by normalization (`file`, `pack`, `manual_edit`).
  - `normalization_pipeline_version`: version string of the normalization pipeline that produced the current entity state (e.g., `wb-norm-v1.3`).
  - `universe_pack_id`: optional identifier tying the entity to the originating universe/pack when ingested via NS-WB-011; omitted for non-pack inputs.
  - `ingest_timestamp`: ISO8601 timestamp marking when the entity was created or last fully rewritten by normalization or pack ingestion.
  - `patch_history[]`: ordered list; each entry contains `patch_id`, `timestamp` (ISO8601), `author` (human or system actor), and `delta_summary` describing the patch intent/result. Append-only, aligned with NS-WB-002 semantics.
  - `lineage_refs[]`: structured references (e.g., `{ref_type: derived_from|imported_from, ref_id: <entity_or_source_id>, note?: <optional clarifier>}`) capturing upstream entities or source artifacts that informed this entity.
- All provenance fields are descriptive and auditable; they SHALL NOT redefine entity payload schemas nor introduce speculative annotations.

## 3. Module Alignment (Spec-only)
- NS-WB-010 Normalization Engine: stamps `normalization_source` (`file` or `manual_edit`), `normalization_pipeline_version`, and `ingest_timestamp` whenever it produces or rewrites an entity; preserves or extends `lineage_refs` for derived outputs; does not alter patch semantics.
- NS-WB-011 Universe Pack Loader: maps pack identifiers to `universe_pack_id`, sets `normalization_source=pack`, forwards pack-level lineage into `lineage_refs`, and records the pack ingestion time in `ingest_timestamp` before normalization augments the entity.
- NS-WB-012 Debug View: reads and surfaces the stored provenance block (including `patch_history`, `lineage_refs`, `ingest_timestamp`, and source identifiers) for inspection only; it SHALL NOT treat provenance as a ranking or orchestration signal.

## 4. Guardrails
- Provenance MUST NOT include speculative or inferred metadata; only verifiable sources, identifiers, and patch records are allowed.
- Provenance MUST NOT be used as a ranking, retrieval, or Orchestrator decision signal; it is reserved for traceability, debugging, and audit surfaces.
- Provenance field extensions require dedicated follow-up tasks (e.g., NS-WB-014-Impl) and SHALL NOT be assumed or pre-populated outside this spec.

## 5. source_refs Schema (Delta v1)
- `source_refs`: ordered list of `SourceRef` objects attached to WorldbookEntity v2 provenance; this Delta freezes the structure without altering any other WorldbookEntity v2 fields.
- `SourceRef` object:
  - `source_type` (string, required): enumerated value describing the applied source. Recommended values: `raw_knowledge` (normalization of raw files/notes), `universe_pack` (ingest from Universe Pack Loader), `manual_patch` (human or tool-driven patch), `system_migration` (systemic rewrite/migration). Additional values MUST follow the same pattern and be documented in follow-up deltas.
  - `pipeline_version` (string, required): the Normalizer/Loader/Patch pipeline version string responsible for producing or updating the entity during this source application (align to NS-WB-010/011 versioning rules).
  - `timestamp` (ISO8601 string with timezone, required): UTC timestamp when this source was applied to the entity (e.g., `2024-06-01T12:34:56Z`).
- Relationship to WorldbookEntity v2: `source_refs` remains the provenance list for WorldbookEntity v2; this Delta freezes only its internal shape/semantics and does not add/remove any other entity fields.

## 6. Impl Contract (Spec→Impl Bridge)
- Canonical storage path (frozen): provenance MUST be stored under `entity.provenance` (top-level property on WorldbookEntity v2 documents). Loader, Debug View, Consistency Checker, StoryEngine `worldbook_context`, and Provenance Engine SHALL read/write provenance exclusively at this path; no aliases or parallel fields are permitted.
- `provenance.source_refs` implementation contract (frozen):
  - Structure: ordered list `provenance.source_refs: SourceRef[]`.
  - `SourceRef` (required fields): `{source_type: string, pipeline_version: string, timestamp: ISO8601 string with timezone}`; all three fields are mandatory and SHALL be emitted on every append.
  - Ordering semantics: append-only; newer source applications append to the tail. Historical entries SHALL NOT be mutated or reordered unless a dedicated delta permits correction flows.
  - Validation: missing/invalid `source_type`, `pipeline_version`, or `timestamp` SHALL be treated as invalid provenance and fail-closed at write time.
- `provenance.lineage_refs` implementation contract (frozen):
  - Structure: ordered list `provenance.lineage_refs: LineageRef[]` where `LineageRef` = `{ref_type: string, ref_id: string, note?: string}`; `ref_type` and `ref_id` are required, `note` is optional, and no extra fields are implied by this spec.
  - `ref_type` enum (complete, no extensions without new delta):
    - `raw_knowledge_chunk` — lineage points to a normalized chunk/file/section ingested via NS-WB-010.
    - `universe_pack_entry` — lineage cites a specific Universe Pack entry ingested via NS-WB-011/016.
    - `worldbook_entity_derivation` — lineage references another WorldbookEntity v2 that served as an upstream derivation/merge input.
    - `manual_patch_event` — lineage cites a human-triggered patch event captured via NS-WB-002.
    - `automated_patch_event` — lineage cites a tool/automation-triggered patch event captured via NS-WB-002.
    - `migration_step` — lineage cites a controlled migration step that rewrote the entity (pipeline or schema upgrade).
  - Ordering semantics: append-only; new lineage evidence is appended, never overwriting existing references.
- Shared Consumption Contract:
  - Required fields for consumers (Loader/Debug View/Consistency Checker/StoryEngine `worldbook_context`/Provenance Engine): `provenance.source_refs` (with valid `source_type`, `pipeline_version`, `timestamp`), `provenance.lineage_refs` (with valid `ref_type`, `ref_id`), `normalization_pipeline_version`, and `ingest_timestamp`.
  - Fail-closed rule: if any required field is absent or malformed, consumers SHALL treat the provenance block as invalid and surface/stop with an error rather than silently accepting degraded provenance.
  - Determinism: given the same inputs and `pipeline_version`, modules SHALL emit `source_refs` and `lineage_refs` in deterministic order so downstream tools can diff and audit without heuristics.

## ADDED Requirements

### Requirement: Provenance-Block-Completeness
WorldbookEntity v2 instances MUST expose a provenance block containing `normalization_source`, `normalization_pipeline_version`, optional `universe_pack_id`, `ingest_timestamp` (ISO8601), `patch_history[]` entries (`patch_id`, `timestamp`, `author`, `delta_summary`), and `lineage_refs[]` describing upstream sources. This definition is conceptual and SHALL NOT modify existing NS-WB-001 schema semantics.

#### Scenario: Normalization-captures-provenance
- **GIVEN** the Normalization Engine processes a raw file to create a new `location` entity
- **WHEN** it writes the entity to Worldbook v2
- **THEN** the provenance block SHALL record `normalization_source=file`, the active `normalization_pipeline_version`, an `ingest_timestamp` in ISO8601, and include any `lineage_refs` pointing to the raw file or derived entities

### Requirement: Normalization-Provenance-Stamps
Normalization Engine (NS-WB-010) MUST stamp or refresh `normalization_source`, `normalization_pipeline_version`, and `ingest_timestamp` whenever it creates or fully rewrites an entity, while preserving existing `patch_history` and extending `lineage_refs` only with verifiable derivations.

#### Scenario: Pipeline-upgrade-stamps-version
- **GIVEN** a normalization pipeline upgrade to `wb-norm-v1.4` reprocesses a `faction` entity that previously used `wb-norm-v1.2`
- **WHEN** the pipeline emits the updated entity
- **THEN** the provenance block SHALL set `normalization_pipeline_version=wb-norm-v1.4`, keep `normalization_source` consistent (`file` or `pack`), refresh `ingest_timestamp`, and leave existing `patch_history` untouched

### Requirement: Universe-Pack-Provenance-Mapping
Universe Pack Loader (NS-WB-011) MUST set `normalization_source=pack`, populate `universe_pack_id` with the ingested pack/universe identifier, and emit `lineage_refs` that cite originating pack entries or upstream entity ids before the entity proceeds through normalization.

#### Scenario: Pack-ingest-lineage
- **GIVEN** a Universe Pack with id `pack-077` containing a `character` derived from source entity `src-hero-01`
- **WHEN** the Universe Pack Loader ingests and hands off the entity to normalization
- **THEN** the provenance block SHALL include `normalization_source=pack`, `universe_pack_id=pack-077`, an `ingest_timestamp` for the pack load, and a `lineage_refs` entry referencing `src-hero-01`

### Requirement: Patch-History-Accumulation
Patch Flow (NS-WB-002) MUST append to `patch_history[]` in chronological order, recording `patch_id`, `timestamp`, `author`, and `delta_summary` for each applied patch without overwriting prior entries or altering normalization stamps.

#### Scenario: Multiple-patches-recorded
- **GIVEN** a `character` entity already has two patch_history entries
- **WHEN** a new patch `patch-203` authored by `editor-bot` updates `tags` and `ce_signals`
- **THEN** the provenance block SHALL append a third entry with `patch_id=patch-203`, the patch `timestamp` in ISO8601, `author=editor-bot`, and a `delta_summary` describing the tag and CE changes while leaving earlier entries unchanged

### Requirement: Debug-View-Provenance-Inspection
Debug View (NS-WB-012) MUST surface the stored provenance block (`normalization_source`, `normalization_pipeline_version`, `universe_pack_id`, `ingest_timestamp`, `patch_history[]`, `lineage_refs[]`) for inspection while honoring guardrails that forbid using provenance as ranking, retrieval, or orchestration input.

#### Scenario: Inspecting-provenance-without-ranking
- **GIVEN** a Debug View session opens an entity imported from a pack and patched twice
- **WHEN** the view renders entity details
- **THEN** it SHALL display `universe_pack_id`, `normalization_source=pack`, `ingest_timestamp`, the accumulated `patch_history[]`, and `lineage_refs[]` while explicitly avoiding the use of these fields for RAG ranking, template selection, or orchestration decisions

### Requirement: SourceRefs-Provenance-Recording
WorldbookEntity v2 MUST retain `source_refs` as an ordered list of `SourceRef` objects (`source_type`, `pipeline_version`, `timestamp`) whenever Normalization Engine, Universe Pack Loader, or Patch Flow writes or refreshes an entity; each entry SHALL use a valid `source_type`, the active pipeline version string, and a well-formed ISO8601 timestamp.

#### Scenario: SourceRefs-normal-case
- **GIVEN** World Knowledge Normalizer processes raw world knowledge and produces a new entity
- **WHEN** it writes the entity to WorldbookEntity v2
- **THEN** the entity MUST include at least one `SourceRef` where `source_type=raw_knowledge`, `pipeline_version` reflects the running normalization pipeline version, and `timestamp` is a valid ISO8601 UTC string

### Requirement: SourceRefs-Validation-Strictness
Any module attempting to write `source_refs` (Normalizer/Loader/Patch Flow) MUST treat missing or malformed `source_type`, `pipeline_version`, or `timestamp` as invalid and fail-closed (reject or flag the operation) rather than silently accepting incomplete or malformed provenance entries.

#### Scenario: SourceRefs-invalid-rejected
- **GIVEN** Universe Pack Loader attempts to persist an entity with a `SourceRef` missing `pipeline_version` or with an invalid `timestamp`
- **WHEN** the write is validated
- **THEN** the operation SHALL be rejected or marked as an error; the system MUST NOT silently persist incomplete or malformed `source_refs`

### Requirement: SourceRefs-Multi-Source-Aggregation
WorldbookEntity v2 MAY accumulate multiple `SourceRef` entries to reflect distinct applied sources; later entries SHALL append without mutating prior entries, preserving the historical order of applied sources.

#### Scenario: SourceRefs-multi-source
- **GIVEN** an entity was first created from a Universe Pack (`SourceRef` with `source_type=universe_pack`) and later updated by a manual patch
- **WHEN** the patch is applied
- **THEN** a new `SourceRef` SHALL be appended with `source_type=manual_patch`, the patch pipeline version, and an ISO8601 timestamp while retaining the original Universe Pack `SourceRef` in order
