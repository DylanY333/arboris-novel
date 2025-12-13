# Worldbook Patch Flow Specification v2

## 1. Purpose and Scope
- Define how patches from Worldbook Editor v1 (NS-WB-004) merge into Worldbook Entity v2 without modifying backend code.
- Specify patch envelope/schema, validation rules, merge order, and consistency guarantees across entity_base, ce_signals, relations, and tags.
- Describe when RAG metadata syncs occur after merges (spec-only) to keep worldbook → retrieval alignment intact.

## 2. Patch Input Schema (v2)
- Envelope fields: `entity_id` (required), `entity_type` (`character|location|faction|item`), `state_version` (optimistic concurrency), `submitted_by`, `patch_source` (e.g., `editor-v1`), `patch_reason`, `source_refs[]`, `submitted_at`.
- Sections (all optional but validated if present):
  - `entity_base{}`: scalar replacements for base fields (`display_name`, `aliases[]`, `tags[]` excluded here), type-specific fields (e.g., `persona`, `geo`, `territories[]`), and optional `updated_at` override hints.
  - `ce_signals{}`: partial updates keyed by signal type (hook/conflict/timeline/authority/etc.) respecting per-type budgets and controlled vocab where applicable.
  - `relations{add[], update[], remove[]}`: each entry carries `relation_id` (for update/remove), `relation_type`, `target_id`, `target_entity_type`, `directionality` (uni|bi), `strength`, `source_refs`, `last_observed_at`.
  - `tags{add[], remove[], replace_all?bool}`: controlled-vocabulary tags, Template Layer-compatible prefixes (`role:`, `locale:`, `faction:`, etc.), optional `custom_allowed` flag for vetted exceptions.
- Omitted sections make no changes; partial objects merge into existing state; arrays default to deduped merges unless `replace_all` is true.

## 3. Merge Order and Consistency
- Validation and `state_version` check MUST pass before any merge.
- Merge priority (atomic transaction): 1) `entity_base`, 2) `ce_signals`, 3) `relations`, 4) `tags`. Any failure aborts the patch.
- Base field merges replace scalars and dedupe arrays; CE merges patch keys without dropping untouched signals; relation deltas apply after CE so downstream hints can be recomputed; tags apply last to reflect relation-driven eligibility.
- Post-merge entity MUST remain compliant with Worldbook Entity v2 schema and ready for StoryEngine Payload v3 consumption.

## 4. Validation Rules
- Tag vocabulary: enforce Template Layer prefixes, case-normalization, dedupe; reject tags outside controlled vocab unless `custom_allowed=true` and logged in `source_refs`.
- Relation constraints: validate `relation_type` against source/target types (e.g., `member-of` requires `character→faction` or `faction→faction`; `located-in` requires `character|faction|item→location`; prevent self-loops unless relation_type explicitly permits), enforce directionality and mirrored edges for bidirectional types.
- Referential checks: all `target_id` values MUST exist and match declared `target_entity_type`; relation updates require an existing `relation_id`; removals ignore missing edges but record a no-op result.
- CE signals: enforce per-type required keys and soft length budgets; reject updates that drop required signals or exceed budgets.
- Draft diffs from Editor MUST map cleanly to this schema; unknown fields or mismatched types invalidate the patch.

## 5. RAG Metadata Sync (Spec-only)
- After a successful merge, enqueue RAG metadata refresh for the patched `worldbook_id` and any touched relations; refresh MUST read the post-merge entity to rebuild tags, ce_signals, involvement fields, and relation-derived hints.
- Sync triggers whenever `entity_base` (display_name/aliases/entity_type), `tags`, `ce_signals`, or `relations` change; batching is allowed but MUST preserve order relative to `state_version`.
- RAG refresh MUST stamp the new `state_version` and `updated_at` into metadata to keep retrieval filters consistent with Worldbook state.

## ADDED Requirements

### Requirement: Patch-Envelope-and-Schema
Worldbook Patch Flow v2 MUST accept patches that follow the defined envelope (entity_id, entity_type, state_version, source metadata) and sectional payloads (`entity_base`, `ce_signals`, `relations`, `tags`) supporting partial updates and deduped merges.

#### Scenario: Editor submits mixed-field patch
- **WHEN** Worldbook Editor v1 sends a patch for a `character` with a new `display_name`, additional `ce_signals.hook`, one added `relation` to a faction, and `tags.add=[role:mentor]`
- **THEN** the patch SHALL be accepted because it conforms to the envelope, treats omitted sections as no-ops, and structures relation/tag deltas per the schema

### Requirement: Merge-Order-and-Atomicity
Patch application MUST validate inputs, verify `state_version`, and apply changes atomically in the priority order `entity_base → ce_signals → relations → tags`, aborting all changes if any step fails.

#### Scenario: Ordered merge with stale version rejection
- **WHEN** a patch includes base field updates, relation additions, and tag changes but the provided `state_version` is outdated
- **THEN** the system SHALL reject the patch before any merge occurs; if the version is current, it SHALL apply base fields first, then CE signals, then relation deltas, and finally tag mutations in a single transaction

### Requirement: CE-Signal-Merge-and-Budgets
CE signal updates MUST merge per-key without dropping untouched signals, enforce entity-type budgets and required keys, and keep CE vocabularies aligned with StoryEngine payload needs.

#### Scenario: Enforcing CE budget during merge
- **WHEN** a patch attempts to add a `ce_signals.timeline` entry that exceeds the configured length budget for a location
- **THEN** validation SHALL fail the patch, leaving existing CE signals unchanged and preventing subsequent relation or tag merges

### Requirement: Relation-Delta-Validation
Relation deltas MUST validate `relation_type` compatibility, target existence/type, directionality, and dedupe/mirror rules, ensuring the stored relation graph remains consistent across entity types.

#### Scenario: Adding a typed relation with mirroring
- **WHEN** a patch adds a `relation` from a faction to another faction with `relation_type=alliance`, `directionality=bi`, and valid `source_refs`
- **THEN** the merge SHALL create or update mirrored edges with consistent strength/provenance, reject if either faction id is missing, and maintain the relation graph without duplicates

### Requirement: Tag-Vocabulary-and-Control
Tag mutations MUST enforce controlled vocabulary/prefixes, dedupe results, honor `replace_all` semantics when set, and block tags that conflict with Template Layer alignment unless explicitly permitted via `custom_allowed`.

#### Scenario: Blocking invalid tag addition
- **WHEN** a patch tries to add `role:mentor` and `genre:fantasy` without marking the non-templated `genre:` tag as custom
- **THEN** validation SHALL accept `role:mentor`, reject `genre:fantasy` with a clear error, and stop the patch so existing tags remain unchanged

### Requirement: RAG-Metadata-Refresh
Successful patches MUST trigger a RAG metadata refresh that re-derives tags, CE signals, and relation-derived involvement fields using the new `state_version`, ensuring retrieval constraints stay aligned with the updated worldbook entity.

#### Scenario: Sync after relation and tag update
- **WHEN** a patch adds a `member-of` relation linking a character to a faction and appends `faction:rebels` to tags
- **THEN** the system SHALL enqueue a RAG refresh that reindexes the character with updated tags, ce_signals, and involvement fields (`involves_factions`), stamped with the post-merge `state_version`
