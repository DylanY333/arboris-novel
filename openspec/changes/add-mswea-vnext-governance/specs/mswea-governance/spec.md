## ADDED Requirements
### Requirement: Runner Evidence Supremacy
The system SHALL treat runner artifacts (stdout capture plus exit code and metadata) as the sole source of execution evidence.

#### Scenario: Successful run produces canonical evidence
- **WHEN** a task run completes
- **THEN** a runner artifact with full stdout, exit code, and metadata is produced and used as the authoritative record

### Requirement: Preflight Gate
The system SHALL execute a preflight gate before any task run and SHALL block execution if preflight checks fail.

#### Scenario: Preflight failure blocks execution
- **WHEN** required workspace, dependency, or permission checks fail
- **THEN** the run is marked BLOCKED and a handoff is generated without executing the task

### Requirement: Blocked Taxonomy and Assumption Registry
The system SHALL classify all blocking conditions using a fixed blocked taxonomy and SHALL record assumptions with explicit break conditions.

#### Scenario: Assumption break requires human decision
- **WHEN** an assumption break condition is detected during preflight or execution
- **THEN** the run is marked BLOCKED_BY_ASSUMPTION_BREAK and human decision is required

### Requirement: Guard Manifest
The system SHALL use a machine-readable guard manifest to define guard metadata, required environment, and expected artifacts.

#### Scenario: Meta-guard uses manifest as runlist source
- **WHEN** a meta-guard run is requested
- **THEN** the guard manifest is used to determine the guard runlist and validation rules

### Requirement: Policy Pack and Promotion Workflow
The system SHALL compile a policy pack for each run and SHALL require human approval before promoting any policy changes.

#### Scenario: Proposal-only promotion
- **WHEN** evidence indicates a new or updated policy is needed
- **THEN** the system produces a proposal and does not enact changes until explicitly approved by a human

### Requirement: Autonomous Mode Boundaries
The system SHALL define allowed and disallowed behaviors for autonomous mode and SHALL stop with handoff when boundaries are exceeded.

#### Scenario: Boundary violation triggers handoff
- **WHEN** an autonomous run encounters a disallowed action
- **THEN** the run stops and produces a handoff packet for human decision
