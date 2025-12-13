# Universe Pack Data Flow & Canonical Entry Spec v1 (NS-WB-016)

## 1. Purpose and Scope
- Declare the Universe Pack Loader (NS-WB-011-Impl) as the sole legal entry point from Universe Pack payloads into Worldbook systems.
- Describe the canonical flow: Universe Pack (per NS-WB-011 format) → Loader → WorldbookEntity v2[] → downstream consumers (Provenance Engine NS-WB-014-Impl, StoryEngine worldbook_context hydrate, Worldbook Debug View NS-WB-012-Impl, Consistency Checker NS-WB-013-Impl).
- Forbid any module from reading raw Universe Pack content directly, ensuring provenance and normalization guarantees are preserved end-to-end.

## 2. Canonical Data Flow
- Ingestion path: Universe Pack → Universe Pack Loader (NS-WB-011-Impl) → normalized WorldbookEntity v2[] + provenance/relations → downstream modules.
- Loader output includes validated entities, relations, provenance, and pack/world identifiers required by downstream modules; no consumer may bypass Loader logic.
- Downstream consumption:
  - NS-WB-014-Impl Provenance Engine consumes Loader outputs to enrich/trace entities; it MUST not inspect raw pack files.
  - StoryEngine `worldbook_context` hydrate consumes WorldbookEntity v2[] and provenance emitted by Loader to build runtime payloads.
  - NS-WB-012-Impl Worldbook Debug View reads Loader-normalized entities/relations to render debugging surfaces.
  - NS-WB-013-Impl Consistency Checker evaluates Loader outputs for graph/semantic consistency, not raw pack text.

## 3. No-Bypass Guardrails
- Raw Universe Pack files SHALL NOT be parsed or read by downstream modules; only Loader-produced WorldbookEntity v2[]/relations/provenance are authorized inputs.
- Any new ingestion/analysis feature MUST integrate via Loader outputs or extend Loader behavior through a Spec change; direct pack reads are prohibited.
- Loader is responsible for validation, dedupe, and schema alignment; downstream modules SHALL treat its outputs as the single source of truth.

## ADDED Requirements

### Requirement: Loader-As-Sole-Entry
Universe Pack data MUST enter the Worldbook system exclusively through the Universe Pack Loader (NS-WB-011-Impl) before any downstream use.

#### Scenario: Importing a universe pack
- **WHEN** a universe pack formatted per NS-WB-011 is ingested
- **THEN** it SHALL be passed to the Loader, which emits WorldbookEntity v2[] with provenance, and no downstream module SHALL access the raw pack directly.

### Requirement: Provenance-Engine-Consumes-Loader-Output
The Provenance Engine (NS-WB-014-Impl) SHALL consume only Loader-normalized entities/relations/provenance and MUST NOT parse raw packs.

#### Scenario: Trace lineage for entities
- **WHEN** provenance tracing runs on a newly ingested pack
- **THEN** the engine SHALL read provenance attached to Loader outputs to build lineage graphs, without opening the original pack files.

### Requirement: StoryEngine-Uses-Loader-Normalized-Context
StoryEngine `worldbook_context` hydration SHALL source data solely from Loader-produced WorldbookEntity v2[] and associated provenance/relations.

#### Scenario: Hydrating a scene context
- **WHEN** StoryEngine builds `worldbook_context` for a scene
- **THEN** it SHALL pull entities/relations emitted by the Loader (with world/universe ids), and SHALL NOT read raw pack content or bypass validation.

### Requirement: Debug-and-Consistency-Tools-Use-Loader-Outputs
Worldbook Debug View (NS-WB-012-Impl) and Consistency Checker (NS-WB-013-Impl) MUST operate on Loader outputs, never on raw pack files.

#### Scenario: Running graph diagnostics
- **WHEN** the Consistency Checker evaluates a universe
- **THEN** it SHALL inspect the Loader-emitted WorldbookEntity v2 graph and provenance to flag issues, and SHALL reject attempts to read the pack directly.
