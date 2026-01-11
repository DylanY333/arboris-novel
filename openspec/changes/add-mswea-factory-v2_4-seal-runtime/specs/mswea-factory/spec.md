## ADDED Requirements

### Requirement: Seal Request Inbox v1
The system SHALL define a seal request inbox that validates request schema, enforces idempotency by request_id, and queues or rejects requests without executing git operations.

#### Scenario: Valid request enqueued
- **WHEN** a ready.json request matches the required schema
- **THEN** the system MUST enqueue it and append an audit log entry

#### Scenario: Invalid request rejected
- **WHEN** required fields are missing from the request
- **THEN** the system MUST reject it and append an audit log entry

#### Scenario: Duplicate request_id
- **WHEN** a request_id has already been processed
- **THEN** the system MUST skip reprocessing and log the skip

### Requirement: Seal Executor v1
The system SHALL define a seal executor that runs only in Git Station, enforces guard execution before merges/tags, and records audit and dashboard logs.

#### Scenario: Guard failure blocks execution
- **WHEN** any guard fails
- **THEN** the executor MUST stop and record a failure audit entry

#### Scenario: Idempotent execution
- **WHEN** a request_id has already completed
- **THEN** the executor MUST not rerun git operations and MUST record the skip

### Requirement: Daemon Runtime Host v1 (Print-only)
The system SHALL provide print-only launchd and tmux runtime command generation for running the daemon loop without auto-starting services.

#### Scenario: Launchd config generation
- **WHEN** a factory_root and interval are provided
- **THEN** the system MUST output deterministic launchd configuration and install/uninstall commands without executing them

#### Scenario: Tmux command generation
- **WHEN** a factory_root and interval are provided
- **THEN** the system MUST output deterministic tmux commands without executing them
