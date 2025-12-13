# Worldbook Relation Taxonomy Specification v1 (Spec-only)

## 1. Purpose and Scope
- Define a canonical relation taxonomy for WorldbookEntity v2 across Normalization Engine (NS-WB-010), Universe Pack Loader (NS-WB-011), Debug View (NS-WB-012), StoryEngine consumers, and RAG/Universe Pack contexts without changing schemas or APIs.
- Normalize semantics for relation categories (directionality, symmetry, containment, ancestry) and constrain valid entity-type pairings to prevent speculative or conflicting edges.
- Provide guardrails for cycle prevention and ambiguity-free relation usage to support world-context integrity and downstream validation.

## 2. Relation Taxonomy and Semantics
- `belongs_to` (membership/ownership, hierarchical): directional child → parent; used for entity membership or asset custody (e.g., character → faction, item → faction/character, subfaction → faction).
- `located_in` (spatial anchor): directional occupant → container location; forbids cycles; applies to entities that can be positioned (character/item/faction HQ/locations within regions).
- `part_of` (structural containment): directional component → whole; strict containment (no overlap or ambiguous peers); forbids cycles (e.g., district → city, module → vehicle).
- `enemy_of` (hostility/conflict): symmetric; edges MUST be mirrored and consistent in both directions; disallows self-loops.
- `allied_with` (cooperation/alliance): SHOULD be symmetric; mirrored edges SHOULD be normalized; used for cooperative ties between peers (characters or factions).
- `descendant_of` / `ancestor_of` (lineage/heritage): directional descendant → ancestor; cycles are forbidden; inverse is `ancestor_of` (ancestor → descendant) when stored explicitly.
- Optional auxiliary relations (when already recognized by existing specs): `created_by` (item → faction/character/location of origin) and `ideology_of` (concept → faction) are directional and MUST NOT be repurposed beyond those meanings.

## 3. Directionality and Cycle Rules
- Directional relations (`belongs_to`, `located_in`, `part_of`, `descendant_of`/`ancestor_of`, `created_by`, `ideology_of`) MUST follow the defined source→target orientation; reverse edges MUST NOT invert semantics unless explicitly allowed by symmetry rules.
- Symmetric relations (`enemy_of`, `allied_with`) MUST be stored or normalized as mirrored edges with matching semantics; mirroring MUST NOT create hierarchical cycles.
- Hierarchical chains (`belongs_to`, `located_in`, `part_of`, `descendant_of`/`ancestor_of`) MUST be acyclic within a world; any detected cycle SHALL be treated as invalid for normalization/loader/debug consumers.

## 4. Valid Relation Matrix (Entity-Type Compatibility)
- `character ↔ faction`: `belongs_to` (character → faction), `enemy_of` (symmetric), `allied_with` (symmetric).
- `character ↔ character`: `enemy_of` (symmetric), `allied_with` (symmetric), `descendant_of`/`ancestor_of` (directional lineage).
- `character ↔ location`: `located_in` (character → location).
- `character ↔ item`: no taxonomy-defined edge beyond ownership already modeled as `item belongs_to character`; characters SHALL NOT be targets of `located_in`.
- `faction ↔ faction`: `belongs_to` (subfaction → parent), `enemy_of` (symmetric), `allied_with` (symmetric).
- `faction ↔ location`: `located_in` (faction HQ/territory anchor → location), optionally `part_of` when modeling territorial nesting (district-level factions within regions) without cycles.
- `faction ↔ item`: `belongs_to` (item → faction), optional `created_by` (item → faction).
- `location ↔ location`: `located_in` or `part_of` (child → parent location) with strict containment and no cycles.
- `location ↔ item`: `located_in` (item → location).
- `concept ↔ faction`: optional `ideology_of` (concept → faction) when concept type is enabled by downstream specs; no other relation types allowed.
- Speculative or undeclared pairings are forbidden; relation validation MUST reject any relation_type outside this matrix.

## 5. Guardrails
- Only the defined taxonomy is permitted; speculative or re-labeled relation types MUST be rejected by normalization, pack loading, and debug validation.
- Cycles in hierarchical relations (`belongs_to`, `located_in`, `part_of`, `descendant_of`/`ancestor_of`) are invalid; symmetric relations MUST NOT be used to bypass acyclicity.
- Relation records MUST declare clear semantics (relation_type and direction) and MUST align with the entity-type compatibility matrix; ambiguous or conflicting edges are not allowed.
- Symmetric edges (`enemy_of`, `allied_with`) MUST be mirrored with consistent strength/provenance; missing mirrors SHALL be treated as a normalization defect.

## ADDED Requirements

### Requirement: Symmetry-and-Directionality-Enforcement
Worldbook relations SHALL enforce symmetry for `enemy_of` (and SHOULD for `allied_with`) while maintaining strict directionality for `belongs_to`, `located_in`, `part_of`, and lineage edges.

#### Scenario: Mirroring-hostility-and-preserving-hierarchy
- **GIVEN** a faction declares `enemy_of` another faction and a character declares `belongs_to` that faction
- **WHEN** the relation graph is normalized
- **THEN** the `enemy_of` edge SHALL be mirrored on the target faction with matching semantics, and the `belongs_to` edge SHALL remain directional (character → faction) without an inverse membership edge

### Requirement: Entity-Type-Compatibility
Worldbook relations SHALL only connect entity types according to the relation matrix (e.g., `character → faction` with `belongs_to`, `location → location` with `part_of`/`located_in`, `item → faction` with `belongs_to`/`created_by`, `concept → faction` with `ideology_of` when enabled).

#### Scenario: Rejecting-incompatible-endpoints
- **GIVEN** an entity attempts `located_in` pointing from a faction to an item, and a character attempts `belongs_to` another character
- **WHEN** compatibility validation runs
- **THEN** both relations SHALL be rejected as unsupported pairings, while a valid `item belongs_to faction` edge in the same batch SHALL be accepted

### Requirement: Hierarchical-Acyclicity
Hierarchical relations (`belongs_to`, `located_in`, `part_of`, `descendant_of`/`ancestor_of`) SHALL be acyclic within a world; any cycle (direct or indirect) invalidates the involved edges.

#### Scenario: Detecting-nested-cycle
- **GIVEN** Location A `located_in` Location B, Location B `part_of` Location C, and Location C `located_in` Location A
- **WHEN** relation integrity checks execute
- **THEN** the cycle SHALL be flagged and all involved hierarchical edges SHALL be rejected until the acyclicity violation is resolved

### Requirement: Taxonomy-Guardrails
Only relations in the defined taxonomy and matrix SHALL be accepted; speculative relation types or ambiguous directionality MUST be blocked to preserve alignment with NS-WB-001/010/011/012/014 semantics.

#### Scenario: Blocking-speculative-edge
- **GIVEN** a universe pack attempts to add `mentors` and `controls` relation types between entities
- **WHEN** the loader and normalization stages validate relations
- **THEN** the speculative types SHALL be rejected, leaving only taxonomy-approved edges (e.g., `belongs_to`, `enemy_of`, `located_in`) for ingestion
