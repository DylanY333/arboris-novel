## ADDED Requirements

### Requirement: Factory Self-Execution Contract SSOT
The system SHALL define a self-execution contract that permits Factory Daemon merges/tags/pushes only under strict preconditions and prohibits Agent triggers or awareness.

#### Scenario: Preconditions satisfied
- **WHEN** preflight passes, apply window is open, approval is granted, DAG gate is ready, and decision inbox is conflict-free
- **THEN** the system MAY allow Factory Daemon to execute merges/tags/pushes on Git Station with audit

#### Scenario: Agent trigger or awareness
- **WHEN** an Agent output attempts to trigger execution or claims execution occurred
- **THEN** the system MUST block and treat it as a system violation

#### Scenario: Missing audit
- **WHEN** execution lacks required audit fields
- **THEN** the system MUST block execution

### Requirement: Out-of-Band Seal Trigger SSOT
The system SHALL allow seal triggers only from inbox-ready artifacts and SHALL prohibit conversation-driven triggers.

#### Scenario: Non-inbox trigger
- **WHEN** a seal trigger is initiated outside inbox-ready artifacts
- **THEN** the system MUST reject it

### Requirement: Factory Self-Roadmap Import SSOT
The system SHALL require Factory roadmaps and tasks to be registered as SYSTEM projects with mandatory approval.

#### Scenario: Factory roadmap not registered
- **WHEN** a Factory roadmap is detected outside registry tracking
- **THEN** the system MUST require import into the registry and governance flow

### Requirement: Factory Self-Healthcheck Contract
The system SHALL define a self-healthcheck that detects unapproved SYSTEM tasks, missing audit events, apply-window bypass, and Agent-triggered execution attempts.

#### Scenario: Self-healthcheck detects bypass
- **WHEN** bypass or unapproved execution is detected
- **THEN** the system MUST flag the violation

### Requirement: SYSTEM Roadmap Dashboard Contract
The system SHALL define a read-only dashboard that surfaces SYSTEM rule enforcement status, pending approvals, and recent guard triggers.

#### Scenario: Dashboard generation
- **WHEN** the dashboard is generated
- **THEN** it MUST be read-only and intended for human review

### Requirement: Decision Aging & Reminder Contract
The system SHALL define reminder rules for unresolved SYSTEM decisions without altering execution state.

#### Scenario: Decision exceeds aging threshold
- **WHEN** a SYSTEM decision remains unresolved beyond the threshold
- **THEN** the system MUST generate a reminder without changing state
