# Universe Pack Format Spec v1 (Spec-only)

## 1. Purpose and Scope
- Define the Universe Pack v1 container that holds a complete world or universe worth of Worldbook data (entities, tags, relations, rules, provenance) for upstream ingestion.
- Serve as the unified input for NS-WB-011-Impl (Loader) and NS-WB-010-Impl (Normalization), aligning outputs with Worldbook Entity v2 (NS-WB-001), Patch Flow (NS-WB-002), and Worldbook RAG Integration (NS-WB-003) without altering existing schemas.
- Support single-world and multi-world packaging while preserving compatibility with StoryEngine Payload v3 `worldbook_context`.

## 2. Pack Types
- `single-world`: Encapsulates one coherent world with `world_id`, world-level `tags`, `rules`, `relations`, and `entities[]` scoped to that world. `universe_id` is optional as a routing hint.
- `multi-world`: Encapsulates multiple worlds under one `universe_id`. Contains `worlds[]`, each mirroring the single-world structure with its own `world_id`, `tags`, `rules`, `relations`, and `entities[]`. Cross-world relations MAY be expressed when explicitly annotated with source/target world scope.
- Both types MUST carry the same structural primitives (entities as Worldbook Entity v2, relations honoring NS-WB-001, provenance), differing only in the number of worlds and the presence of `universe_id`/`worlds[]`.

## 3. Core Pack Structure (MUST)
- `pack_type`: `single-world` or `multi-world`.
- `universe_id`: Identifier for a universe; REQUIRED for `multi-world`, OPTIONAL for `single-world` packs that later aggregate.
- `world_id`: Identifier for the contained world; REQUIRED for `single-world`. For `multi-world`, provided inside each `worlds[].world_id`.
- `worlds[]` (multi-world only): Array of world blocks; each block includes `world_id`, `tags[]`, `rules{}`, `entities[]`, `relations[]`, and optional per-world `provenance`.
- `entities[]`: Array of Worldbook Entity v2 payloads (per NS-WB-001) with `entity_type` in `character|location|faction|item`, controlled `tags[]`, `ce_signals{}`, and `relations[]` using the NS-WB-001 relation schema. In `multi-world`, entities MUST be scoped by the containing world block or carry an explicit `world_id` tag.
- `tags[]`: World-level descriptors (genre/setting tags such as `仙俠`, `科幻`, `奇幻`, `locale:arctic`, `tone:grim`) compatible with Template Layer vocabularies and reused by RAG indexing.
- `relations[]`: Cross-entity relations adhering to NS-WB-001 relation typing/directionality/strength, carrying `source_refs` and optional world scoping for cross-world edges. Per-world relations SHOULD live with the world block; cross-world edges MAY live at the pack level with explicit world identifiers.
- `rules{}`: Structured world constraints:
  - `social_rules`: Etiquette, taboos, cultural norms that gate character/faction behaviors.
  - `power_system`: Magic/tech/修為 hierarchies, resource constraints, advancement rules.
  - `geography` (optional): World geography anchors (regions, climate zones, traversal constraints).
  - `cosmology` (optional): Planes, dimensions, or celestial rules impacting travel, power, or timeline.
- `provenance{}`: Pack-level provenance (see Section 4), applied to all contained worlds unless overridden per world.
- `state_version`/`updated_at` (optional): Versioning markers to align with Patch Flow envelopes without altering NS-WB-001 payload fields.

## 4. Provenance and Traceability
- `provenance.source_files[]`: Required list of source file references (paths/URIs/checksums) used to assemble the pack.
- `provenance.normalization_pipeline_version`: Required tag naming the normalization pipeline version that prepared the pack inputs.
- `provenance.captured_at`/`author`/`notes` (optional): Additional traceability fields allowed at pack or per-world scope for audit and dedupe, without modifying Worldbook Entity v2 payload shapes.
- Provenance MUST stay attached through ingestion, Patch Flow packaging, and StoryEngine hydration to preserve auditability.

## 5. Integration Points
- **NS-WB-010-Impl ingestion**: Universe Pack is the canonical upstream format; NS-WB-010-Impl SHALL read `pack_type`, `world_id|universe_id`, `entities[]`, `relations[]`, and `rules{}` to emit validated Worldbook Entity v2 payloads and Patch Flow-ready envelopes without introducing new schema fields.
- **RAG metadata**: RAG indices SHALL index `world_id`/`universe_id` (if present) and world-level `tags[]` to filter retrieval contexts; involvement and relation-derived signals reuse NS-WB-003 mappings without redefining fields.
- **StoryEngine Payload v3**: `payload_v3.worldbook_context` SHALL be hydratable from Universe Pack slices, carrying `world_id|universe_id`, selected `entities[]`, `relations`, `tags`, and `selection_reason`/`source_refs` consistent with NS-WB-001/003 expectations.

## 6. Validation and Guardrails
- `entity_id` uniqueness: No duplicate `id` values within a pack; `multi-world` packs MUST dedupe across all worlds to avoid cross-world collisions.
- Relation safety: All relations MUST obey NS-WB-001 constraints (typed edges, valid targets, preserved directionality/strength) and cannot introduce new relation types.
- Speculation bans: Universe Packs MUST NOT contain speculative tags or CE signals; assertions require evidence in `source_refs` or must be quarantined prior to pack inclusion.
- Pack consistency: `pack_type` MUST align with structure (e.g., `single-world` SHALL NOT include multiple `world_id`s; `multi-world` SHALL carry `universe_id` and `worlds[]`).
- Provenance completeness: `source_files[]` and `normalization_pipeline_version` MUST be present at least at the pack level before ingestion.

## 7. Requirements and Scenarios

### Requirement: Single-World-Pack-Completeness
A `single-world` Universe Pack MUST include `world_id`, world-level `tags[]`, `rules{social_rules,power_system}`, `entities[]` conforming to NS-WB-001, and `relations[]` scoped to that world, all backed by required provenance.

#### Scenario: Load a single-world pack into normalization
- **GIVEN** a `single-world` pack with `world_id="aurora"`, genre tags `["奇幻","locale:arctic"]`, populated `social_rules`/`power_system`, and `entities[]` that are valid Worldbook Entity v2 records with supporting `source_refs`
- **WHEN** NS-WB-010-Impl ingests the pack
- **THEN** it SHALL accept all entities and relations without schema changes, preserve provenance, and emit Patch Flow-ready envelopes bound to `world_id="aurora"`

### Requirement: Multi-World-Pack-Partitioning
A `multi-world` Universe Pack MUST carry `universe_id` plus `worlds[]`, where each world block holds its own `world_id`, `tags[]`, `rules{}`, `entities[]`, and `relations[]`; any cross-world edges MUST explicitly annotate source and target world scope.

#### Scenario: Cross-world relations stay explicit
- **GIVEN** a `multi-world` pack with `universe_id="constellation"` containing worlds `w1` and `w2` plus a `hostile-to` relation between factions from different worlds annotated with their `world_id`s
- **WHEN** the Loader reads the pack
- **THEN** it SHALL retain per-world partitions, apply world-scoped provenance, and accept the cross-world edge only because both endpoints declare their world scope under NS-WB-001 relation rules

### Requirement: RAG-and-Worldbook-Context-Signal-Propagation
Universe Pack `world_id|universe_id` and world-level `tags[]` MUST be reusable by RAG metadata indexing and by StoryEngine Payload v3 `worldbook_context` without altering NS-WB-001/003 field shapes.

#### Scenario: RAG index filters by world signals
- **GIVEN** a Universe Pack with `universe_id="constellation"`, `world_id="aurora"`, and tags `["奇幻","locale:arctic"]`
- **WHEN** RAG metadata is refreshed from the pack
- **THEN** the index SHALL persist `world_id|universe_id` and `tags[]` as retrieval filters so StoryEngine queries can scope `worldbook_context` slices to the intended world

### Requirement: Validation-and-Guardrails-Enforcement
Universe Pack validation MUST reject duplicate entity ids, relations that violate NS-WB-001 constraints, missing required provenance fields, or speculative tags/CE signals lacking evidence.

#### Scenario: Block duplicate entity ids
- **GIVEN** a pack where two entities share the same `id` and a relation references an undefined target
- **WHEN** NS-WB-011-Impl validates the pack prior to ingestion
- **THEN** it SHALL fail the pack, flag the duplicate and invalid relation, and prevent emission into Patch Flow until corrected

## Delta v1 — Cross-World Relations Scope (world_scope)
- Field name freeze: Relation objects MUST use the exact field name `world_scope`.
- Allowed values: `same_world`, `cross_world`, `unspecified` (lower snake_case tokens aligned to NS-WB-011 naming).
- Semantics and defaults:
  - Cross-world relations MUST specify `world_scope=cross_world`; omission is invalid.
  - Same-world relations MUST specify `world_scope=same_world`; omission is only tolerated in a strictly `single-world` pack and is treated as `unspecified` ≈ `same_world`. In `multi-world` packs, omission is invalid even when endpoints share a `world_id`.
  - `unspecified` is only valid for legacy single-world relations and is semantically equivalent to `same_world`; any use on cross-world edges or within `multi-world` packs is invalid.
  - Any other value renders the relation invalid.
- Consumer contracts:
  - Loader MUST preserve `world_scope` values as provided and MUST NOT invent them; when absent in a `single-world` pack, it MAY interpret the scope as `unspecified` (equivalent to `same_world`) but SHALL fail closed elsewhere.
  - Consistency Checker MUST validate `world_scope` against the allowed set and against relation endpoint world identifiers, rejecting or flagging mismatches or missing values where required.
  - StoryEngine `worldbook_context` hydration MUST propagate `world_scope` without renaming or aliasing so downstream reasoning honors declared scope.
  - Patch Flow/versioning that touches relations MUST retain `world_scope`; scope changes require explicit relation updates.

## ADDED Requirements
### Requirement: Relation-World-Scope-Field-Freeze
Relation payloads SHALL expose `world_scope` with frozen snake_case tokens for scope intent.

#### Scenario: Encode relation with frozen scope field
- **GIVEN** a relation being added to a Universe Pack
- **WHEN** the relation schema is populated
- **THEN** the payload MUST contain a `world_scope` field using one of `same_world|cross_world|unspecified` with no aliases

### Requirement: Same-World-Relation-Scope
Same-world relations SHALL declare `world_scope=same_world`; only strictly single-world packs may omit it, which is treated as `unspecified` equivalent to `same_world`.

#### Scenario: Same-world relation scopes to same_world
- **GIVEN** a relation whose source and target belong to the same `world_id`
- **WHEN** the relation is encoded in the Universe Pack
- **THEN** `world_scope` MUST be `same_world`; omission is only acceptable in a `single-world` pack where it is interpreted as `unspecified` ≈ `same_world`

### Requirement: Cross-World-Relation-Scope
Cross-world relations SHALL declare `world_scope=cross_world` and include both endpoint world identifiers.

#### Scenario: Cross-world relation requires explicit cross_world
- **GIVEN** a relation whose source and target belong to different `world_id`s in a `multi-world` pack
- **WHEN** the relation is encoded
- **THEN** `world_scope` MUST be present and set to `cross_world`, and the relation MUST be rejected if the field is missing or set to any other value

### Requirement: Missing-Or-Invalid-World-Scope-Handling
Relations with missing or invalid `world_scope` SHALL fail closed in multi-world contexts and SHALL NOT be auto-repaired.

#### Scenario: Loader rejects invalid world_scope
- **GIVEN** a relation in a `multi-world` pack with `world_scope` absent or set to `other_world`
- **WHEN** the Loader or Consistency Checker consumes it
- **THEN** the relation MUST be marked invalid and not emitted into Patch Flow until corrected

### Requirement: Checker-World-Scope-Consistency
Consistency Checker SHALL validate `world_scope` against relation endpoint worlds and report mismatches.

#### Scenario: Checker flags scope mismatch
- **GIVEN** a relation declaring `world_scope=same_world` while its endpoints cite different `world_id`s
- **WHEN** the Checker validates the pack
- **THEN** it MUST raise a scope mismatch error and block the relation from downstream StoryEngine hydration
