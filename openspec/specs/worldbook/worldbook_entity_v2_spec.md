# Worldbook Entity Specification v2

## 1. Purpose and Scope
- Define a unified Worldbook data standard that covers characters, locations, factions, and items for Novel System v2.
- Align five axes: CE signals (entity metadata), Template Layer entity tags, Orchestrator v2/v3 data augmentation, StoryEngine Payload v3 worldbook_context, and cross-entity relations/lineage.
- Serve as the authoritative schema for higher-layer features that depend on persistent world knowledge (role consistency, geography, power structures, artifacts).

## 2. Entity Types and Base Fields
- Supported `entity_type`: `character`, `location`, `faction`, `item`.
- Base fields (all types): `id` (stable, unique), `display_name`, `aliases[]`, `entity_type`, `tags[]` (template-friendly, controlled vocabulary), `ce_signals{}` (high-signal summaries), `relations[]`, `state_version`, `source_refs[]`, `updated_at`.
- Character: `persona` (bio/voice), `goals`, `conflicts`, `traits`, `skills`, `faction_ids[]`, `home_location_id`, `inventory_item_ids[]`.
- Location: `geo` (region/coordinates or abstract anchor), `climate`, `culture`, `rules` (local constraints), `host_faction_ids[]`, `notable_character_ids[]`, `risk_level`.
- Faction: `ideology`, `scope`, `assets`, `territories` (location_ids), `alliance_edges[]` (faction↔faction), `notable_members[]` (character_ids), `strength_score`.
- Item: `category`, `rarity`, `capabilities`, `limitations`, `origin` (location/faction), `current_owner_id`, `attunement` or `usage_cost`.

## 3. Shared Fields, CE Signals, and Relations
- `tags[]`: template-layer friendly labels (e.g., `role:mentor`, `locale:cyberpunk`, `faction:rebels`) used for prompt templating and orchestrator filters.
- `ce_signals{}`: compressed, high-signal metadata per entity type (e.g., hook/conflict anchors, timeline anchors, stakes, authority level) sized for CE/prompt budgets.
- `relations[]`: typed edges with `target_id`, `relation_type` (e.g., `member-of`, `located-in`, `owns`, `hostile-to`, `protects`, `ancestral-to`), `directionality` (uni/bidirectional), `strength` (0-1 or enum), `source_refs`, `last_observed_at`.
- All relations MUST tolerate cross-type links (character↔location/faction/item, faction↔faction, item↔faction/location) and preserve provenance for audit and rehydration.

## 4. StoryEngine Payload v3: `worldbook_context`
- Payload v3 MUST carry `worldbook_context` as a scoped, scene-relevant slice: `entities[]` (denormalized per type with ce_signals/tags), `relation_graph` (typed edges), `scope` (e.g., scene/arc/global), `selection_reason`, `source_refs`, `budget` (token/field budget decisions).
- `worldbook_context.entities[].id` MUST align with `character_context` and `scenario_context` ids; duplicated persona fields defer to `character_context` as the authoritative source.
- `worldbook_context.template_tags[]` expose entity `tags` to Template Layer/Prompt assembly, enabling placeholder binding and safety filters.
- `worldbook_context.hints` MAY include CE-compressed cues (e.g., local rules, faction tensions, item constraints) to steer generation and evaluator checks.

## 5. Orchestrator v2/v3 Integration
- Orchestrator v2 SHALL accept `worldbook_hints` (entity ids/tags/relations) as filters and augmentation seeds when selecting templates or RAG contexts.
- v3 iterations MAY enrich or rewrite `worldbook_context` with additional relation edges, reconciled tags, or CE-compressed summaries when evaluator/feedback indicates inconsistencies.
- Template selection MUST treat worldbook tags/relations as constraints for eligibility (e.g., only templates compatible with `locale:arctic` and `faction:rebels` when those are active).

## ADDED Requirements

### Requirement: Worldbook-Entity-Types-and-Base-Fields
Worldbook v2 MUST support at least four entity types (`character`, `location`, `faction`, `item`) sharing the base fields (`id`, `display_name`, `aliases`, `entity_type`, `tags[]`, `ce_signals`, `relations[]`, `state_version`, `source_refs`, `updated_at`), with type-specific extensions as defined in Section 2.

#### Scenario: Persisting a typed worldbook entity
- **WHEN** a new `location` entry is created for a city
- **THEN** the system SHALL assign a stable `id`, capture `tags` (e.g., `locale:steampunk`), store `ce_signals` (climate/risk anchors), attach `relations` (hosts factions, located-in region), and mark `state_version`/`updated_at` for downstream consumers

### Requirement: Worldbook-Shared-Fields-and-CE-Signals
Worldbook entities MUST expose `tags[]` for Template Layer placeholders, `ce_signals{}` for high-signal compression, and `relations[]` with typed, cross-entity edges that include provenance (`source_refs`) and edge strength.

#### Scenario: CE signals feed template assembly
- **WHEN** a scene template requests `role:mentor` and `locale:arctic`
- **THEN** Orchestrator SHALL pull matching entities by tags, supply their `ce_signals` (mentor hook, arctic constraints) into prompt assembly, and pass relation provenance to keep alignment auditable

### Requirement: Worldbook-Relations-Graph
Worldbook MUST maintain a typed relation graph where edges are cross-type, directional or bidirectional as declared, normalized (mirrored when symmetric), and annotated with `relation_type`, `strength`, `source_refs`, and `last_observed_at`.

#### Scenario: Normalizing faction alliance edges
- **WHEN** a faction marks an alliance with another faction
- **THEN** the system SHALL write `alliance` edges in both directions with consistent `strength` and shared `source_refs`, making the relation available to Template Layer filters and StoryEngine payload assembly

### Requirement: Payload-v3-Worldbook-Context
StoryEngine Payload v3 MUST include `worldbook_context` containing the scoped `entities[]`, `relation_graph`, `template_tags[]`, `hints`, `selection_reason`, and `source_refs`, aligned by `id` with `character_context`/`scenario_context`, and respecting token/field budgets set in `budget`.

#### Scenario: Injecting worldbook slice into payload
- **WHEN** StoryEngine prepares a scene set in a rebel-held arctic city
- **THEN** it SHALL assemble `worldbook_context` with the city location, active faction, mentor character, and key items (if any), include their tags/ce_signals, add relation edges (faction controls city, character belongs to faction), and record selection_reason/budget decisions

### Requirement: Orchestrator-v2-Hints-and-Augmentation
Orchestrator v2 MUST accept `worldbook_hints` (entity ids/tags/relations) as inputs to retrieval/rerank, ensure selected templates are compatible with those hints, and optionally return augmented `worldbook_context` fields (e.g., inferred relations or reconciled tags) for Payload v3.

#### Scenario: v2 query constrained by worldbook hints
- **WHEN** Orchestrator v2 receives a request with `worldbook_hints` indicating `locale:arctic` and `faction:rebels`
- **THEN** it SHALL filter or rerank templates to respect those constraints, surface the matching template(s) with compatible beats, and, if additional relations are inferred (e.g., city blockade), append them to the returned `worldbook_context` for StoryEngine

### Requirement: Orchestrator-v3-Worldbook-Iteration
Orchestrator v3 iterations MUST reconcile evaluator feedback or StoryEngine signals by updating `worldbook_context` (relations/tags/ce_signals) and persisting iteration lineage, allowing Payload v3 rehydration with corrected or enriched worldbook data.

#### Scenario: v3 fixes inconsistent faction alignment
- **WHEN** evaluator feedback flags a mismatch between a character’s faction in payload and worldbook records
- **THEN** Orchestrator v3 SHALL reconcile the mismatch (update relation edges/tags), write the corrected `worldbook_context` back with iteration lineage, and instruct StoryEngine to regenerate with the aligned faction data
