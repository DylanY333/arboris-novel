# World Knowledge Normalization Spec v1 (Spec-only)

## 1. Purpose and Scope
- Define how raw domain texts (weapons/buildings/culture/society/religion/history/etc.) normalize into Worldbook Entity v2 records without changing schemas or code paths.
- Align normalization outputs with Worldbook Entity v2 (NS-WB-001), Patch Flow v2 (NS-WB-002/003), RAG Integration (WB-003), and StoryEngine Payload v3 `worldbook_context`.
- Spec-only: implementation deferred to NS-WB-010-Impl and downstream automation in NS-WB-011.

## 2. Supported Knowledge Sources
- Unstructured/semistructured files: Markdown, plain text, HTML snippets, story notebooks.
- Structured payloads: JSON/YAML exports, tables (CSV/TSV), spreadsheets, and lightweight schemas from external wikis or sheets.
- Each source MUST retain provenance (`source_refs`, authorship, capture time) for downstream audit and dedupe.
- Source-to-entity typing: weapons/gear → `item`; buildings/settlements/regions → `location`; culture/religion/government/movements → `faction`; magic systems/ritual schools → `faction` (system) or `item` (artifact) depending on container; species/clades/creatures → `faction` (group) or `character` (notable individual) aligned to Worldbook v2 typing.

## 3. Normalization Pipeline and Targets
- Pipeline phases: intake → classify → canonicalize `display_name|aliases|entity_type` → apply controlled vocabularies (`tags`, CE) → derive relations/CE signals → emit Worldbook Entity v2-compatible payloads.
- Output entities MUST conform to Worldbook Entity v2 types (`character|location|faction|item`) with controlled `tags[]`, `ce_signals{}`, and `relations[]` per existing vocabularies.
- Canonicalization spans `display_name`, `aliases`, `entity_type`, `category`, `tags`, `ce_signals`, `relations`, `source_refs`, and `state_version` without introducing schema changes or non-v2 fields.

## 4. Validation and Guardrails
- Fail-closed: reject or quarantine entities lacking minimal completeness (display_name, entity_type, at least one tag or CE anchor) or missing required per-type signals.
- Deduplicate by normalized `display_name` + `aliases` + salient CE anchors; flag near-duplicates for human review rather than merging silently.
- Block ambiguous relations (unknown target_id/type) and speculative CE/tag assertions; require evidence or mark as `uncertain` for human gating.
- Enforce controlled vocabulary and relation compatibility rules consistent with Worldbook Patch Flow validation.

## 5. CE Signals and Integration Points
- CE signals compress hooks/timeline/authority/conflict/locale cues sized for CE/Template Layer budgets; tags stay Template Layer-compatible (`role:`, `locale:`, `faction:`, `item:`, `tone:`, etc.) and speculative signals are blocked unless explicitly quarantined.
- Relations map to the v2 relation graph (`member-of`, `located-in`, `owns`, `hostile-to`, `alliance`, `ancestral-to`, etc.) with directionality, strength, and provenance preserved for audit.
- Normalized output feeds Patch Flow v2 envelopes (`entity_base`, `ce_signals`, `relations`, `tags`) for merge; no schema changes introduced here.
- RAG metadata ingestion MUST reuse normalized `tags`, `ce_signals`, and relation-derived involvement fields as defined in WB-003, and StoryEngine Payload v3 `worldbook_context` MUST be able to hydrate from normalized entities/relations with provenance and selection_reason intact.

## 6. Canonical Ingest Contract (Delta v1)
- `normalize()` (the full normalization pipeline) is the sole legal entry point for creating new WorldbookEntity v2 records or performing major rebuilds; any attempt to bypass normalization from raw domain data is non-compliant.
- Universe Pack Loader (NS-WB-011) MUST transform pack payloads into intermediate structures, then invoke `normalize()` to produce final WorldbookEntity v2 instances; it SHALL NOT emit unnormalized entities directly from pack contents.
- Patch Flow (NS-WB-002) applies only to already-normalized entities for incremental updates; it SHALL NOT create new entities from raw domain data nor overwrite normalization-owned semantics.
- Debug View (NS-WB-012), StoryEngine `worldbook_context`, and Consistency Checker surfaces SHALL consume only normalized WorldbookEntity v2 outputs; raw/unnormalized data is out of scope for official Worldbook state.

## 7. Requirements and Scenarios

### Requirement: Knowledge-Source-Intake
The normalization pipeline MUST ingest Markdown, plain text/HTML snippets, JSON/YAML exports, and table-like sources (CSV/TSV/spreadsheet), extracting provenance (`source_refs`, author, captured_at) and segmenting content into candidate world knowledge units before typing.

#### Scenario: Ingest mixed-format lore pack
- **WHEN** a lore pack arrives containing a Markdown history, a CSV of weapons, and a JSON snippet of faction info
- **THEN** the pipeline SHALL parse each format, attach provenance to every candidate unit, and queue them for type/tag/CE extraction without dropping source metadata

### Requirement: Entity-Typing-and-Tag-Normalization
The pipeline MUST classify candidates into Worldbook Entity v2 types (`character|location|faction|item`), normalize `display_name`/`aliases`, and emit controlled `tags[]` and `ce_signals{}` aligned with Template Layer vocabularies and CE budgets, avoiding new schema fields.

#### Scenario: Normalize a rebel fortress description
- **WHEN** a Markdown paragraph describes a rebel fortress in the arctic with notable defenses
- **THEN** the pipeline SHALL emit a `location` entity with `tags` like `locale:arctic`, `faction:rebels`, `role:stronghold`, CE signals capturing defense hook/timeline anchors, and no extra schema fields beyond Worldbook v2

### Requirement: Relation-Mapping-and-Strength
Extracted relations from raw text MUST map to Worldbook relation types (`member-of`, `located-in`, `owns`, `hostile-to`, `alliance`, `ancestral-to`, etc.), preserve directionality/strength, dedupe mirrored edges when bidirectional, and include `source_refs` for audit.

#### Scenario: Map faction membership and hostility
- **WHEN** text states “The Frost Wardens control Glacier City and are rivals to the Iron Consortium”
- **THEN** normalization SHALL write `located-in` from faction to city, `member-of` from city’s garrison characters (if present), and `hostile-to` edges between the two factions with mirrored strength and shared provenance

### Requirement: Validation-and-Deambiguation-Guardrails
The pipeline MUST reject incomplete or ambiguous entities (missing type/display_name or required CE anchors), quarantine near-duplicates based on name/alias/CE similarity, and block relations with unknown targets or speculative tags/CE signals unless flagged for human review.

#### Scenario: Block underspecified cultural note
- **WHEN** a snippet mentions “Ancient rites revered by the old ones” without names, locations, or actors
- **THEN** the pipeline SHALL quarantine it as ambiguous (no entity_type or tags/relations), preventing insertion into Worldbook until human review resolves the gaps

### Requirement: Patch-Flow-and-RAG-Integration
Normalized entities MUST be packaged into Patch Flow v2 envelopes (entity_base/ce_signals/relations/tags) compatible with NS-WB-002/003 validation, reuse Worldbook RAG metadata mappings (tags, ce_signals, involvement fields), and hydrate StoryEngine Payload v3 `worldbook_context` with provenance and selection_reason preserved.

#### Scenario: Publish normalized faction to downstream systems
- **WHEN** a faction dossier is normalized
- **THEN** it SHALL be emitted as a patch-ready envelope that passes Patch Flow validators, triggers RAG metadata refresh with derived involvement fields, and can be pulled into payload_v3.worldbook_context with source_refs and state_version intact

### Requirement: Canonical-Ingest-Normalize-Only
All new WorldbookEntity v2 records MUST be created through `normalize()`; any direct construction from raw domain data that skips normalization is non-compliant.

#### Scenario: Raw Ingest Contract
- **GIVEN** a new raw world knowledge payload (e.g., weapon description)
- **WHEN** the system ingests the payload
- **THEN** the pipeline MUST call `normalize()` to produce the WorldbookEntity v2 record and SHALL NOT write directly to Worldbook without normalization

### Requirement: Universe-Pack-Loader-Normalization
Universe Pack Loader MUST route pack-derived entities through `normalize()` (or the full normalization pipeline) before they become WorldbookEntity v2; it SHALL NOT emit unnormalized entities from pack contents.

#### Scenario: Universe Pack Loader Contract
- **GIVEN** a Universe Pack file with multiple entities
- **WHEN** the Universe Pack Loader builds the WorldbookEntity list
- **THEN** it MUST call `normalize()` (or the complete normalization pipeline) and SHALL NOT construct WorldbookEntity v2 records directly from the pack without normalization

### Requirement: Patch-Flow-No-New-Entities
Patch Flow MAY patch existing normalized WorldbookEntity v2 records but MUST NOT create new entities directly from raw data or overwrite normalization-owned fields without passing through `normalize()`.

#### Scenario: Patch Flow Contract
- **GIVEN** an existing normalized WorldbookEntity v2
- **WHEN** Patch Flow receives raw data intended to create a new entity (not an update)
- **THEN** the action is prohibited; the raw data MUST be sent through `normalize()` before it can become a formal WorldbookEntity v2 record
