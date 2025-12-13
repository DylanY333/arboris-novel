# Worldbook Editor Specification v1

## 1. Purpose and Scope
- Define the UI/UX contract for Worldbook Editor v1, the visual entry point for managing Worldbook Entity v2 records (characters, locations, factions, items) without changing backend pipelines.
- Ensure edits preserve Template Layer tag alignment, CE signal budgets, relation integrity, and StoryEngine Payload v3 compatibility.
- Cover browse, edit, diff, and save workflows; defer execution/storage mechanics to existing backend services.

## 2. Views and Navigation
- Single workspace that can display and switch across four entity types: `character`, `location`, `faction`, `item`.
- Sidebar filters for tags, entity type, relation counts, and updated_at ranges; list/grid view of entities with ce_signals badges and relation highlights.
- Detail pane with tabbed sections: Overview (display_name, aliases, tags), CE Signals, Relations, Type-Specific fields, Source Refs/History, Diff.
- Inline validation and draft status indicators; no destructive edits without confirmation.

## 3. Entity Data Surfaces (aligned to Worldbook Entity v2)
- Base fields surfaced for all types: `display_name`, `aliases[]`, `tags[]`, `ce_signals{}`, `relations[]`, `state_version`, `source_refs[]`, `updated_at`.
- Character tab covers `persona`, `goals`, `conflicts`, `traits`, `skills`, `faction_ids[]`, `home_location_id`, `inventory_item_ids[]`.
- Location tab covers `geo`, `climate`, `culture`, `rules`, `host_faction_ids[]`, `notable_character_ids[]`, `risk_level`.
- Faction tab covers `ideology`, `scope`, `assets`, `territories[]`, `alliance_edges[]`, `notable_members[]`, `strength_score`.
- Item tab covers `category`, `rarity`, `capabilities`, `limitations`, `origin`, `current_owner_id`, `attunement|usage_cost`.

## 4. Editing Rules
- Tags: controlled vocabulary with Template Layer-compatible prefixes (e.g., `role:`, `locale:`, `faction:`); enforce dedupe, casing, and invalid-prefix warnings.
- CE signals: edited in constrained text/structured inputs with soft length budgets; require selection of signal type per entity (hook/conflict/timeline/authority) to keep payload-friendly.
- Relations: created via picker (search by id/display_name) with required `relation_type`, optional directionality/strength, and provenance `source_refs`; cross-type links allowed.
- Type-specific edits validated before save; required fields flagged inline; disabled backend mutations if validation fails.

## 5. Diff and Save Behavior
- Editor keeps a draft buffer per entity; changes compared against last loaded `state_version` and shown in Diff tab (added/removed/edited fields, relation deltas).
- Save issues a patch request with optimistic concurrency using `state_version`; conflicts prompt reload-and-merge flow without auto-overwrite.
- Autosave is opt-in; manual save always available; save result shows what fields were persisted and any rejected changes with reasons.

## 6. Template Layer Tag Alignment
- Tag picker references Template Layer controlled vocabularies and highlights gaps/mismatches; warns on tags that are not eligible for template binding.
- Shows how selected tags map to Template Layer placeholders (e.g., `role:mentor` -> `{{mentor}}`) and prevents removal of tags currently referenced by bound templates unless user confirms.

## 7. StoryEngine Payload v3 Touchpoints
- Editor exposes a preview of how the entity would appear in `worldbook_context` (tags, ce_signals, relation graph slice) without invoking StoryEngine.
- Save flow records readiness flags for payload inclusion (e.g., `payload_ready`, missing ce_signals) but does not trigger generation; StoryEngine/Orchestrator remain unchanged.
- Relations and tags edited here must remain consumable by Orchestrator v2/v3 filters referenced in Payload v3.

## ADDED Requirements

### Requirement: Multi-Entity-Workspace
The Editor MUST allow browsing and editing of four entity types (`character`, `location`, `faction`, `item`) in a single workspace with shared navigation and per-type detail tabs reflecting Worldbook Entity v2 fields.

#### Scenario: Browse typed worldbook inventory
- **WHEN** the user opens Worldbook Editor v1
- **THEN** they SHALL see a filterable list segmented by entity_type with inline tags/ce_signals badges and can open any entity to a detail pane showing its type-specific sections

### Requirement: Tag-Template-Alignment
The Editor MUST enforce tag entry using Template Layer-compatible prefixes, surface placeholder mappings, and warn before removing tags currently aligned to template bindings.

#### Scenario: Add tag with template alignment
- **WHEN** the user adds `role:mentor` to a character
- **THEN** the tag picker SHALL validate the prefix, show the mapped template placeholder, and allow save only if the tag is in the controlled vocabulary or explicitly acknowledged as custom

### Requirement: CE-Signals-and-Relations-Editing
The Editor MUST provide structured inputs for `ce_signals{}` and `relations[]`, requiring signal type selection and relation metadata (`relation_type`, directionality/strength, `source_refs`) while permitting cross-entity links.

#### Scenario: Create cross-type relation with CE signal update
- **WHEN** the user edits a location to add `ce_signals.timeline_anchor` and links a faction with `relation_type=hosts`
- **THEN** the Editor SHALL enforce signal length/type constraints, require relation provenance, and save both updates together in the draft before allowing a patch request

### Requirement: Diff-and-Save-Workflow
The Editor MUST maintain a draft buffer, display field-level diffs against the last loaded `state_version`, and perform optimistic saves that reject on version conflicts while preserving the draft for manual merge.

#### Scenario: Resolve save conflict
- **WHEN** a user saves changes to a character whose `state_version` is outdated
- **THEN** the save SHALL fail with a conflict notice, keep the user’s draft intact, and prompt a reload to merge diffs instead of overwriting the newer backend state

### Requirement: Payload-v3-Context-Preview
The Editor MUST render a non-executing preview of how the current entity state would appear in StoryEngine Payload v3 `worldbook_context` (tags, ce_signals, relation slice, selection_reason placeholders) without calling backend generation.

#### Scenario: Preview payload slice
- **WHEN** the user opens the Payload Preview tab after editing tags and relations
- **THEN** the Editor SHALL show the projected `worldbook_context` fragment (entity snapshot plus relation edges) and flag any missing fields that would block payload_ready status without sending data to StoryEngine
