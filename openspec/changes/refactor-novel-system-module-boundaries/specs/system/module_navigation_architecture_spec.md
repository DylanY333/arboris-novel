## ADDED Requirements

### Requirement: Bounded-Context-Architecture-Backbone
Novel System SHALL use exactly five bounded contexts as the top-level architecture navigation backbone: `Data & Knowledge`, `Composition Engine`, `Author Experience`, `Governance & Release Truth`, and `Platform & Runtime`.

#### Scenario: Runtime path classified into a bounded context
- **GIVEN** a runtime file path such as `backend/app/services/story_engine/payload_builder.py`
- **WHEN** architecture inventory and module registry are generated
- **THEN** the path SHALL resolve to a single bounded context and SHALL NOT remain unclassified

### Requirement: Canonical-Module-Registry
The system SHALL maintain a machine-readable module registry that records, at minimum, `module_id`, `bounded_context`, `purpose`, `runtime_paths`, `prompt_assets`, `contracts`, `ui_surfaces`, `tests`, `owners`, `upstream_modules`, and `downstream_modules`.

#### Scenario: Engineer looks up a module without grep archaeology
- **GIVEN** an engineer needs to inspect `StoryEngine`
- **WHEN** they open the registry entry for that module
- **THEN** they SHALL be able to find its runtime paths, prompt assets, public contracts, UI surfaces, and tests from one record

### Requirement: High-Value-Module-Ownership
The following modules MUST have explicit canonical ownership and path maps: `Orchestrator`, `StoryEngine`, `PromptEngine`, `Worldbook`, `WritingDesk`, and `OpenClaw Assistant`.

#### Scenario: Ownership map exists for high-value modules
- **GIVEN** the architecture freeze is published
- **WHEN** a reviewer inspects any of the six high-value modules
- **THEN** they SHALL find a canonical path map, dependency map, prompt ownership map, and UI/API route map for that module

### Requirement: Runtime-Navigation-Separation
Generated artifacts, review outputs, and evidence bundles SHALL NOT be treated as the primary navigation surface for runtime modules.

#### Scenario: Runtime lookup prefers product code over generated artifacts
- **GIVEN** a reviewer wants the source of the `Worldbook` runtime module
- **WHEN** they consult the architecture navigation system
- **THEN** runtime code and contracts SHALL appear before generated QA/release artifacts, and generated artifacts SHALL be marked as non-primary navigation surfaces

### Requirement: Future-Project-Skeleton-Extraction
Once the current module registry and bounded contexts stabilize, the project SHALL support extraction of a reusable future-project skeleton containing the module taxonomy, prompt registry contract, UI/API/backend ownership layout, governance layout, and indexing requirements.

#### Scenario: New project starts from the architecture skeleton
- **GIVEN** the current repo has a stabilized architecture registry
- **WHEN** a new Novel System-adjacent project is created
- **THEN** it SHALL be able to start from the extracted skeleton instead of recreating mixed product/prompt/governance layouts from scratch
