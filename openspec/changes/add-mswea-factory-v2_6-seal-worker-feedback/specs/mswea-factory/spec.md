## ADDED Requirements

### Requirement: Seal Worker Input Contract
The system SHALL accept seal requests only from FACTORY-048a ready.json inputs located in the canonical inbox and SHALL reject any non-canonical inputs.

#### Scenario: Canonical ready.json input
- **WHEN** a ready.json is found under decision_inbox/seal_requests/ and matches the FACTORY-048a schema
- **THEN** the seal worker MAY process it

#### Scenario: Non-canonical input
- **WHEN** a request is found outside the canonical inbox or fails FACTORY-048a validation
- **THEN** the seal worker MUST reject the request

### Requirement: Seal Worker Pre-steps
The system SHALL run Git Station doctor fix (FACTORY-051) and patch delivery policy validation (FACTORY-053) before attempting any patch application.

#### Scenario: Doctor fix required
- **WHEN** a ready.json request is accepted
- **THEN** the seal worker MUST invoke the FACTORY-051 doctor fix step before applying patches

#### Scenario: Patch policy validation
- **WHEN** a patch is identified for application
- **THEN** the seal worker MUST validate it via FACTORY-053 and reject non-format patches

### Requirement: Conflict Packet Fallback
The system SHALL emit a FACTORY-054 conflict packet when patch application fails and MUST mark the request as failed/rejected.

#### Scenario: Patch application failure
- **WHEN** patch apply fails or is unrecoverable
- **THEN** the seal worker MUST emit a conflict packet and mark the request failed

### Requirement: Result Feedback
The system SHALL publish seal results to dashboards and request-specific summaries for read-only consumption.

#### Scenario: Result feedback publication
- **WHEN** seal worker receipts or audit events are available
- **THEN** the system MUST emit dashboard summaries and per-request status files
