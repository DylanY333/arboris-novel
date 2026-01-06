# P6 Advice Feedback v1

## ADDED Requirements

### Requirement: Feedback Event Model
The system SHALL record advice feedback events with fields: advice_id, action, timestamp, and optional reason; author_id MAY be present.

#### Scenario: Record feedback event
- **WHEN** a feedback event is created for an advice_id
- **THEN** the event SHALL include advice_id, action, and timestamp
- **AND** reason and author_id MAY be empty

### Requirement: Feedback Action Allowlist
The system SHALL accept only these feedback actions: accept, reject, ignore.

#### Scenario: Reject invalid action
- **WHEN** a feedback action is outside the allowlist
- **THEN** the system SHALL reject the request

### Requirement: Explicit Feedback API
The system SHALL expose an explicit feedback API that only records events and returns an event_id.

#### Scenario: Accept valid feedback
- **WHEN** the feedback API receives a valid advice_id and action
- **THEN** it SHALL return 200 and an event_id
- **AND** it SHALL NOT modify any writing content or snapshots

### Requirement: Feedback Audit Logger
The system SHALL log feedback events to a feedback audit trail separate from advice generation audit.

#### Scenario: Audit feedback event
- **WHEN** a feedback event is recorded
- **THEN** the audit entry SHALL include event_id, advice_id, action, and timestamp
- **AND** it SHALL NOT include full writing content

### Requirement: Feedback Single-Shot Guard
The system SHALL allow only one feedback event per advice_id per author (or equivalent identity).

#### Scenario: Block duplicate feedback
- **WHEN** the same author submits feedback for the same advice_id twice
- **THEN** the second attempt SHALL be rejected

### Requirement: Feedback Runtime Observe Guard
The system SHALL provide an observe-only guard that reports feedback runtime health.

#### Scenario: Observe feedback runtime
- **WHEN** the observe guard runs
- **THEN** it SHALL emit POLICY_P6_FEEDBACK_OBSERVE=PASS on success
