## ADDED Requirements

### Requirement: GitNexus-Enablement-Prerequisite
Architecture caller/callee validation SHALL NOT be considered complete until GitNexus indexing is enabled for the canonical repo or an approved read-only mirror index is established.

#### Scenario: Architecture review is blocked by missing index
- **GIVEN** GitNexus reports no indexed repositories for Novel System
- **WHEN** architecture dependency validation is requested
- **THEN** the review SHALL mark graph-based dependency truth as incomplete and SHALL require an enablement or mirror-index step

### Requirement: Mandatory-Architecture-Flows
The indexed architecture graph SHALL support, at minimum, queryable execution or dependency traces for `StoryEngine`, `Orchestrator`, `PromptEngine`, `Worldbook`, and `WritingDesk/OpenClaw`.

#### Scenario: Reviewer queries a mandatory flow
- **GIVEN** GitNexus indexing is enabled
- **WHEN** a reviewer queries `StoryEngine`
- **THEN** the graph SHALL return enough symbol and process information to verify the module registry against actual call structure

### Requirement: Canonical-vs-Mirror-Authority
If GitNexus indexing is performed on a read-only mirror rather than the canonical repo directly, the architecture system SHALL record that the canonical source remains the macA repo and the mirror is indexing-only infrastructure.

#### Scenario: Mirror index does not replace canonical source
- **GIVEN** GitNexus uses a read-only mirror index
- **WHEN** architecture truth is documented
- **THEN** the system SHALL identify the macA canonical repo as authoritative and the mirror index as a derived analysis surface
