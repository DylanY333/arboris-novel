## ADDED Requirements

### Requirement: Agent–Execution Boundary SSOT v1
The system SHALL define and enforce a strict boundary where Agents only produce descriptors/proposals/packets and MUST NOT execute shell, git, or filesystem actions.

#### Scenario: Agent attempts execution
- **WHEN** an Agent output includes execution intent or commands
- **THEN** the system MUST block the output and record evidence of the violation

### Requirement: Execution Descriptor Schema v1
The system SHALL define a typed execution descriptor schema with required fields and explicit prohibitions on embedded commands.

#### Scenario: Descriptor validation
- **WHEN** a descriptor is missing required fields or contains shell content
- **THEN** the descriptor MUST be rejected before inbox acceptance

### Requirement: Agent Output Inbox Contract v1
The system SHALL provide an inbox that is append-only and does not execute content, serving as the staging area for Agent outputs.

#### Scenario: Inbox staging
- **WHEN** a descriptor is submitted to the inbox
- **THEN** it MUST be stored immutably and MUST NOT trigger execution

### Requirement: Delayed Apply Window Contract v1
The system SHALL require an explicit apply window with timezone for any execution and MUST block execution outside the window.

#### Scenario: Missing apply window
- **WHEN** an execution request lacks a valid apply window
- **THEN** the system MUST block execution

### Requirement: Agent Output Lint Policy v1
The system SHALL lint Agent outputs for execution patterns and block outputs that match forbidden patterns.

#### Scenario: Lint detects execution pattern
- **WHEN** the output contains git or shell mutation patterns
- **THEN** the lint MUST fail with evidence and block the output

### Requirement: Agent Productivity Metrics Contract v1
The system SHALL track Agent productivity using descriptor acceptance and approval signals, excluding execution success metrics.

#### Scenario: Metrics collection
- **WHEN** productivity metrics are computed
- **THEN** execution success rate MUST NOT be used as a KPI

### Requirement: Human Approval Packet Contract v1
The system SHALL provide approval packets where humans can only approve, reject, or defer without editing execution content.

#### Scenario: Human approval action
- **WHEN** a human reviews an approval packet
- **THEN** the allowed actions MUST be limited to approve, reject, or defer
