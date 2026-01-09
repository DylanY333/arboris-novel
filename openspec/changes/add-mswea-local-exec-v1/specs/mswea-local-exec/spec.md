## ADDED Requirements
### Requirement: Local Executor Contract SSOT
The system SHALL define an SSOT contract for the local executor inbox, manifest schema, audit schema, locking, and execution steps.

#### Scenario: Contract headings present
- **WHEN** the contract is authored
- **THEN** it includes inbox layout, manifest schema, locking, execution steps, audit schema, and failure semantics

### Requirement: Local Executor Engine
The system SHALL provide a local executor that reads inbox manifests in deterministic order and produces an append-only audit log.

#### Scenario: DRY-RUN default
- **WHEN** the executor runs without apply flags
- **THEN** it prints intended git commands and writes audit entries with mode DRY_RUN

#### Scenario: APPLY mode
- **WHEN** MSWEA_LOCAL_EXEC_APPLY=1 is set
- **THEN** it executes git commands in the Git Station clone and writes audit entries with result PASS/FAIL/BLOCKED

### Requirement: Failure Semantics
The system SHALL classify git write permission failures as BLOCKED (not FAIL) and emit NEXT_STEP guidance.

#### Scenario: Git write blocked
- **WHEN** a git write operation fails due to lock or permission issues
- **THEN** the executor records BLOCKED and sets NEXT_STEP to the git write fix pack

### Requirement: Scheduling Helpers
The system SHALL provide print-only scheduling helpers and an ops runbook to automate local execution.

#### Scenario: Print-only scheduling
- **WHEN** a scheduling helper is invoked
- **THEN** it prints launchctl/cron instructions and does not mutate system schedulers by default

### Requirement: Inbox Enqueue Helper
The system SHALL provide a helper that converts a cached patch into an inbox manifest and patch file with a deterministic id.

#### Scenario: Deterministic enqueue id
- **WHEN** the same cached patch is enqueued multiple times
- **THEN** the resulting manifest id is identical
