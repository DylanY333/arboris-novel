# Worldbook Consistency Rules Specification v1

## 1. Purpose and Scope
- Establish baseline consistency rules for Worldbook Entity v2 data across normalization (NS-WB-010), Universe Pack Loader (NS-WB-011), and StoryEngine/Orchestrator world-context consumers without altering existing schemas or APIs.
- Constrain entity, tag, CE-signal, relation, world-level, and provenance integrity so normalization/loader implementations can share a single validation contract.
- Align with NS-WB-001/002/003/010/011; no new entity fields, relation types, or CE-signal categories are introduced by this spec.

## 2. Applicability and References
- Applies to Worldbook entities ingested from universe packs, normalization outputs, or persisted worldbook stores that claim NS-WB compliance.
- Worldbook Entity definitions, CE-signal taxonomy, and relation vocab are inherited from NS-WB-001 and Worldbook Entity v2; this spec only expresses consistency rules over that existing surface.

## 3. Entity-Level Consistency Rules
- Required, non-null fields for each entity: `id` (stable), `entity_type`, `display_name`, `state_version`, `updated_at`, `world_id` (or explicit world scoping from container), `universe_id` where present, `normalization_source`, and `pack_source`.
- `entity_type` MUST be one of `character|location|faction|item`; systems that accept `concept` MUST treat it as a constrained conceptual entity (see type rules below) or reject it explicitly—no silent coercion to supported types.
- Base fields (`tags[]`, `aliases[]`, `ce_signals{}`, `relations[]`, provenance fields) MUST NOT contain null/empty entries; arrays dedupe and preserve declared ordering guarantees from upstream specs.
- Type-specific restrictions:
  - Character: `faction_ids`, `home_location_id`, and `inventory_item_ids` (if present) MUST reference existing entities in the same world; characters MUST NOT carry location-only fields (`geo`, `climate`) or faction-only fields (`ideology`, `territories`).
  - Location: `host_faction_ids` and `notable_character_ids` (if present) MUST reference existing entities in the same world; locations MUST anchor `located_in` edges only to locations or regions allowed by NS-WB relation vocab.
  - Faction: `territories` and `alliance_edges` MUST reference existing `location`/`faction` ids in the same world; factions MUST NOT expose location-only fields or item inventories.
  - Item: `origin` and `current_owner_id` MUST reference existing entities compatible with NS-WB relation rules (locations/factions/characters in the same world); items MUST NOT declare `geo` or `territories`.
  - Concept (when enabled by a downstream capability): scoped to a single world/universe, limited to conceptual metadata (`display_name`, `tags`, `ce_signals`, `relations`), and MUST NOT declare spatial anchors (`geo`, `located_in`), inventories, or faction/location-exclusive fields; systems that do not support `concept` MUST reject such entities during validation.

## 4. Tag Consistency Rules
- `tags[]` MUST come from the controlled vocabulary already assumed by the Worldbook system (Template Layer-compatible prefixes, NS-WB tag catalog); speculative or free-form tags are forbidden unless an existing spec explicitly whitelists them.
- Tag lists MUST be normalized (case rules per NS-WB), deduped, and scoped to the entity’s world/universe; tag additions MUST NOT invent new vocab entries.

## 5. CE-Signal Consistency Rules
- `ce_signals{}` MUST use only the CE-signal taxonomy defined in NS-WB-001; no new categories or keys are allowed.
- Required per-type CE signals (as defined in NS-WB-001) MUST be present and non-empty; optional signals, when provided, MUST respect size/budget limits from upstream specs.

## 6. Relation Integrity Rules
- Relations MUST reference existing `entity_id` values that match the declared `relation_type` compatibility; references across worlds/universes are invalid unless the relation type explicitly allows cross-world linkage in existing specs.
- Supported relation checks (non-exhaustive): `belongs_to`/`part_of` chains MUST NOT form cycles; `located_in` MUST target a `location`; `enemy_of` and `allied_with` MUST connect compatible entities (typically faction↔faction or entity↔faction) with mirrored directionality rules per NS-WB relation vocab.
- Relations MUST include required provenance per upstream specs and MUST NOT include null targets or relation_type placeholders.

## 7. World-Level Integrity Rules
- `world_id` and `universe_id` MUST NOT conflict (no mixing ids across worlds inside a single entity or relation set); entities declared inside a container world MUST match that container’s identifiers.
- `location`, `faction`, and `item` entities MUST reference a valid world scope; relations and tag semantics MUST align to that same world/universe unless explicitly designated as cross-world by an existing spec.

## 8. Provenance Consistency Rules
- `normalization_source` and `pack_source` MUST be present and non-empty for every entity; provenance fields MUST NOT be nulled during normalization or pack loading.
- `source_refs` (when provided) MUST contain at least one concrete reference and MUST stay aligned with relation and CE-signal assertions.

## ADDED Requirements

### Requirement: Entity-Field-Completeness-and-Type-Guards
Worldbook entities SHALL include non-null required fields (`id`, `entity_type`, `display_name`, `state_version`, `updated_at`, `world_id`/container scope, `universe_id` when applicable, `normalization_source`, `pack_source`) and SHALL enforce type-specific field compatibility for `character`, `location`, `faction`, `item`, and any explicitly allowed `concept` entities.

#### Scenario:
- GIVEN a universe pack provides a `character` missing `display_name` and with `geo` fields attached
- WHEN the Normalization Engine validates the entity for ingestion
- THEN it SHALL reject the entity for missing a required field and for including a location-only field that violates the `character` type guard

### Requirement: Tag-Vocabulary-Alignment
Worldbook tag sets SHALL be limited to the controlled vocabulary defined by existing NS-WB tag catalogs and SHALL reject speculative or free-form tags that are not pre-registered.

#### Scenario:
- GIVEN an imported faction includes tags `[\"role:antagonist\", \"genre:solarpunk\"]` where `genre:` is not in the approved vocabulary
- WHEN the Universe Pack Loader performs consistency checks
- THEN it SHALL accept `role:antagonist`, reject `genre:solarpunk` as speculative, and fail the entity load until tags comply with the vocab

### Requirement: Relation-Referential-and-Acyclicity
Worldbook relations SHALL reference existing entity ids of compatible types, enforce acyclicity for `belongs_to`/`part_of` chains, and constrain `located_in`, `enemy_of`, and `allied_with` edges to valid targets per NS-WB relation vocab.

#### Scenario:
- GIVEN two factions that each declare `belongs_to` the other and a character `located_in` a faction instead of a location
- WHEN consistency checks run on the relation graph
- THEN they SHALL flag the cyclic `belongs_to` chain as invalid, reject the character’s `located_in` target, and block the graph until relations are corrected

### Requirement: World-and-Provenance-Integrity
Worldbook entities and relations SHALL maintain consistent `world_id`/`universe_id` scoping and SHALL carry non-empty `normalization_source` and `pack_source` provenance fields through normalization and pack loading.

#### Scenario:
- GIVEN an item references `world_id=W1` while its relation edges target factions in `world_id=W2`, and its `pack_source` is empty
- WHEN the Normalization Engine evaluates the entity
- THEN it SHALL reject the item for cross-world linkage and missing provenance, preventing ingestion until `world_id` alignment and `pack_source` are fixed

## Checker Implementation Authorization (Delta v1)

### MUST Rules
- rule_id: RELATION_COMPATIBILITY
  - condition: relations MUST only connect entity types allowed by the NS-WB-015 relation taxonomy and compatibility matrix (including directionality); disallowed pairings are errors.
  - severity: error
  - notes: mirrors existing vocab; no new relation types are implied.
- rule_id: RELATION_SYMMETRY
  - condition: relation pairs marked symmetric in NS-WB-015 (e.g., `allied_with`, `enemy_of` when defined as symmetric) MUST appear with mirrored edges; missing mirrors are errors.
  - severity: error
- rule_id: RELATION_ACYCLIC
  - condition: relations that forbid cycles in NS-WB-015 (`belongs_to`/`part_of` chains and other taxonomy-declared acyclic edges) MUST be cycle-free within a world scope.
  - severity: error
- rule_id: DANGLING_RELATION_REF
  - condition: relation targets MUST reference existing entity ids within the applicable world/universe scope; missing targets are errors.
  - severity: error
- rule_id: DUPLICATE_ENTITY_ID
  - condition: entity ids MUST be unique within the evaluated world/universe scope; duplicate ids are errors.
  - severity: error
- rule_id: WORLD_SCOPE_INTEGRITY
  - condition: when `world_id`/`universe_id` fields are present per this spec, entities and relations MUST align to their container scope; cross-world links are errors unless the relation type is explicitly allowed by NS-WB-015.
  - severity: error

### Optional Rules (MAY) — Explicit Allow/Deny
- Provenance required-field checks: AUTHORIZED (MAY implement). Checker MAY fail entities missing `normalization_source` or `pack_source` or with those fields empty, per NS-WB-014 provenance definitions; no additional provenance fields are evaluated.
- Tags validation: AUTHORIZED (MAY implement). Scope is limited to verifying tags are non-empty and belong to the existing NS-WB controlled vocabulary/Template Layer-compatible prefixes already defined; checker MUST NOT invent or enforce speculative vocabularies.
- CE-signal validation: AUTHORIZED (MAY implement). Checker MAY ensure `ce_signals{}` keys are limited to the NS-WB-001 taxonomy and required-per-type signals; it MUST NOT introduce new CE categories or alternate severity scales.
- Cross-world guards: AUTHORIZED (MAY implement). Checker MAY reject relations that cross `world_id`/`universe_id` boundaries unless NS-WB-015 explicitly allows the relation type to be cross-world; no new scoping concepts are added.
- CLI runner: FORBIDDEN (MUST NOT implement). Running/packaging a CLI is outside this authorization delta and not part of this spec.

### Output Contract (Checker Findings)
- Finding record fields are fixed to: `rule_id` (string from authorized rule set), `severity` (`"error"` | `"warn"`), `entity_id` (nullable/optional), `message` (human readable), `context` (key/value map, serializable).
- No additional fields are permitted in checker output; implementations MUST NOT emit extra metadata.
- Findings MUST be deterministic for identical inputs. Ordering MUST be stable (e.g., sort by severity descending, then `rule_id`, then `entity_id` when present).
- Messages/context MAY include identifiers needed to understand the violation but MUST NOT introduce new schema concepts.

### Requirement: Relation-Taxonomy-Enforcement
#### Scenario:
- GIVEN a `character` declares `located_in` a `faction` and a `faction` declares `allied_with` another faction without a mirrored edge
- WHEN the checker runs rule_ids `RELATION_COMPATIBILITY` and `RELATION_SYMMETRY`
- THEN it SHALL emit deterministic findings at `severity=error` for the incompatible `located_in` target and the missing symmetric `allied_with` edge using the authorized output contract

### Requirement: Dangling-and-Duplicate-Detection
#### Scenario:
- GIVEN two entities share the same `id` inside one `world_id`, and a relation points to an `entity_id` that does not exist in that world
- WHEN the checker evaluates the set using `DUPLICATE_ENTITY_ID` and `DANGLING_RELATION_REF`
- THEN it SHALL raise `error` findings for both the duplicate id and the dangling reference, with stable ordering and context limited to the offending ids

### Requirement: Provenance-Checks-Authorization
#### Scenario:
- GIVEN an entity omits `pack_source` while providing all other required fields
- WHEN the checker applies the optional provenance rule (if enabled under `Optional Rules`)
- THEN it MAY emit an `error` finding under `Provenance required-field checks` while remaining silent on any provenance fields not named by NS-WB-014

### Requirement: Output-Contract-Stability
#### Scenario:
- GIVEN the checker processes the same worldbook input twice containing a cycle in `belongs_to`
- WHEN it emits findings for `RELATION_ACYCLIC`
- THEN both runs SHALL produce identical outputs constrained to `rule_id`, `severity`, `entity_id`, `message`, and `context`, ordered deterministically by severity, `rule_id`, and `entity_id`
