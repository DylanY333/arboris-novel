# Worldbook Debug View Specification v1 (Spec-only)

## 1. Purpose and Scope
- Define the canonical, read-only Debug View for inspecting Worldbook Entity v2 records (character, location, faction, item) without altering backend code or schemas.
- Provide a single visualization contract for frontend Debug UI and backend Debug API that aligns with Worldbook Entity v2 (NS-WB-001), Patch Flow v2 (NS-WB-002), World Knowledge Normalization (NS-WB-010), Universe Pack Format (NS-WB-011), and Worldbook RAG Integration (NS-WB-003).
- Focus on inspection and traceability for ingestion (Universe Pack), normalization, and patch application flows; mutation remains out of scope.
- This surface assumes all inspected entities are normalized via NS-WB-010 `normalize()` (canonical ingest) and SHALL NOT treat raw/unnormalized inputs as authoritative Worldbook state.
- Debug View consumes only normalized WorldbookEntity v2 produced through the NS-WB-010 `normalize()` canonical ingest entry; raw or unnormalized sources are not displayed as authoritative state.

## 2. Display Fields (Entity Snapshot)
- Entity identity: `entity_id` (Worldbook v2 `id`), `label` (Worldbook v2 `display_name`), `entity_type` (`character|location|faction|item`) aligned with NS-WB-001.
- Tags: controlled Template Layer-compatible `tags[]` as stored on the entity; no speculative tags may be added in the view.
- CE signals: `ce_signals{}` exactly as persisted for the entity type (hooks/conflict/timeline/authority/etc.), respecting NS-WB-001 and NS-WB-010 budgets.
- Relations: `relations[]` rendered from stored edges with `relation_type`, `target_id`, `target_entity_type`, `directionality`, `strength`, and `source_refs`; MUST support at least `member-of` (belongs_to), `hostile-to` (enemy_of), `alliance` (allied_with), `located-in`, and `part-of` mappings without inventing new relation types.
- Provenance: normalization source_refs (NS-WB-010 outputs), Universe Pack source (pack identifiers/source_files per NS-WB-011), and Patch Flow history (state_version, patch_source, submitted_by/source_refs per NS-WB-002) surfaced as stored metadata; no new provenance fields introduced.

## 3. Debug Layout (Read-only)
- Left panel: Entity Tree grouped or filterable by `entity_type` (character/location/faction/item) using available labels and ids to select a focus entity.
- Right panel: Metadata Panel showing the selected entity’s `entity_id`, `label`, `entity_type`, `tags[]`, `ce_signals{}`, `relations[]`, and provenance sources.
- Bottom panel: Relations Graph visualizing nodes for entities and edges for stored relations (at least `member-of`/`hostile-to`/`alliance`/`located-in`/`part-of`), honoring directionality/strength annotations.

## 4. Integration Points (Spec-only)
- Backend Debug API SHALL return a full entity snapshot suitable for the Debug View: core identity fields, tags, ce_signals, relations with provenance, and normalization/universe pack/patch flow source metadata. No routes/handlers are defined here; payload shape MUST reuse Worldbook Entity v2 fields and Patch Flow provenance.
- Frontend Debug UI SHALL render the Entity Tree (left) from available entity list/grouping, the Metadata Panel (right) from the selected entity snapshot, and the Relations Graph (bottom) from relation edges/nodes; inputs are conceptual (props/state) and SHALL not define UI framework specifics.

## 5. Guardrails
- Read-only: Debug View SHALL NOT perform edits, patches, or mutations of Worldbook entities; any mutation actions are out of scope or disabled.
- No speculation: Debug View MUST NOT fabricate tags, CE signals, or relations; it only visualizes stored data with provenance.
- Purpose-bound: Debug View is for inspection and debugging of Universe Pack ingestion, World Knowledge Normalization outputs, and Patch Flow behavior; it SHALL not redefine schemas or runtime contracts.

## ADDED Requirements

### Requirement: Entity-Tree-Rendering
The Debug View MUST present entities grouped or filterable by `entity_type` in a left-side tree, enabling selection without altering stored data.

#### Scenario:
- GIVEN a set of `character`, `location`, `faction`, and `item` entities loaded from Worldbook Entity v2
- WHEN the Debug View initializes
- THEN the left panel SHALL group or filter entities by type, display their labels/ids, and allow the user to select an entity for inspection

### Requirement: Metadata-Panel-Completeness
The Metadata Panel MUST show the selected entity’s core fields (`entity_id`, `label`, `entity_type`, `tags`, `ce_signals`) plus `relations` and provenance aligned to NS-WB-001/002/010/011.

#### Scenario:
- GIVEN a selected entity from the tree
- WHEN it is displayed in the right-side Metadata Panel
- THEN the panel SHALL surface `entity_id` (`id`), `label` (`display_name`), `entity_type`, stored `tags[]`, `ce_signals{}`, `relations[]` (typed edges), and provenance from normalization outputs, Universe Pack inputs, and Patch Flow history without introducing new fields

### Requirement: Relations-Graph-Visualization
The Relations Graph MUST visualize stored relation edges, honoring relation types, directionality, and strength across supported entity types.

#### Scenario:
- GIVEN entities with relations including `member-of` (belongs_to), `hostile-to` (enemy_of), `alliance` (allied_with), `located-in`, and `part-of`
- WHEN the Debug View renders the bottom Relations Graph
- THEN it SHALL draw nodes for involved entities and edges reflecting the stored relation_type/directionality/strength, matching Worldbook Entity v2 records without inventing edges

### Requirement: Read-Only-Guardrails
The Debug View MUST block or exclude any actions that would mutate Worldbook data, keeping the surface strictly observational.

#### Scenario:
- GIVEN that the Debug View is open
- WHEN a user attempts an action that would change entity data (e.g., edit tags/relations/ce_signals)
- THEN the action SHALL be unavailable, disabled, or out of scope, ensuring no edits or patches are executed from the Debug View

### Requirement: Provenance-Traceability
The Debug View MUST expose stored provenance for the selected entity covering normalization sources, Universe Pack inputs, and Patch Flow history to support auditing without schema changes.

#### Scenario:
- GIVEN an entity ingested from a Universe Pack, normalized (NS-WB-010), and later patched (NS-WB-002)
- WHEN it is shown in the Metadata Panel
- THEN the panel SHALL surface the stored source_refs and identifiers that trace normalization output, Universe Pack source_files/pack identifiers, and Patch Flow submissions (state_version/patch_source) so reviewers can audit lineage without adding new provenance fields
