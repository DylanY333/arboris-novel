## ADDED Requirements

### Requirement: Prompt-Asset-Taxonomy
Prompt assets SHALL be classified into exactly three categories: `runtime prompts`, `reference library`, and `governance prompt artifacts`.

#### Scenario: Prompt asset receives a single classification
- **GIVEN** a prompt file under `backend/prompts/writing.md`
- **WHEN** prompt asset classification is generated
- **THEN** it SHALL be marked as a runtime prompt and SHALL NOT simultaneously be classified as reference-only or governance-only

### Requirement: Prompt-Ownership-and-Consumption-Linkage
Every runtime prompt asset SHALL record which module owns it, which runtime flow consumes it, and whether it is a canonical runtime asset or reference-only material.

#### Scenario: Prompt ownership can be resolved from one record
- **GIVEN** a reviewer inspects a runtime prompt used by StoryEngine generation
- **WHEN** they consult the prompt asset registry
- **THEN** they SHALL be able to identify the owning module, consuming flow, and prompt classification without relying on filename inference

### Requirement: Registry-and-Contract-Linkage
`novel_engine_registry_v1.json`, `voice_registry_v1.json`, runtime prompt files, overlay refs, manifests, and review packets SHALL link through a single prompt ownership and locator model.

#### Scenario: Engine registry reference resolves through the locator
- **GIVEN** an engine registry entry references a prompt overlay
- **WHEN** the prompt locator is evaluated
- **THEN** the system SHALL either resolve that reference to a concrete classified asset or mark it as an unresolved architecture gap

### Requirement: Missing-Overlay-Is-Inventory-Gap
If an engine or runtime contract references a prompt overlay path that does not exist in the canonical repo, the reference SHALL be treated as an inventory gap and SHALL NOT be treated as a valid runtime prompt asset.

#### Scenario: Missing overlay ref fails runtime asset resolution
- **GIVEN** `task_registry/novel_engine_registry_v1.json` references `prompt_overlays/explosive_investigation_v1.json`
- **WHEN** the prompt registry resolves runtime assets
- **THEN** the missing file SHALL be reported as an unresolved gap instead of being silently accepted as a valid prompt source
