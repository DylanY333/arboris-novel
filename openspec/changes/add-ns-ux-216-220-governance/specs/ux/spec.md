# NS-UX-216–220 Governance Spec v1
Status: PROPOSED
Phase: P4
Applies To: Advice / Revision / Explain Outputs

## ADDED Requirements

### Requirement: NS-UX-216 Simulated Intent Prohibition
The system SHALL NOT simulate, assume, or project user intent unless the user explicitly states intent.

#### Scenario: Allowed intent-unknown statement
- **WHEN** the user provides text without an explicit goal
- **THEN** the system states that no explicit goal is present

#### Scenario: Violation intent projection
- **WHEN** the system claims the user wants to restructure content without explicit intent
- **THEN** this requirement is violated

### Requirement: NS-UX-217 Explicit Consent Boundary
The system SHALL require explicit user confirmation before entering advice mode.

#### Scenario: Allowed consent invitation
- **WHEN** the user has not requested advice
- **THEN** the system invites explicit consent (no advice given)

#### Scenario: Violation implicit consent
- **WHEN** the system begins advising without explicit consent
- **THEN** this requirement is violated

### Requirement: NS-UX-218 Authority Neutrality
The system SHALL maintain a neutral, observational tone and SHALL NOT claim authority or correctness over user judgment.

#### Scenario: Allowed neutral framing
- **WHEN** the system describes structure as one possible interpretation
- **THEN** it remains neutral and non-authoritative

#### Scenario: Violation authoritative claim
- **WHEN** the system states its structure is the correct way
- **THEN** this requirement is violated

### Requirement: NS-UX-219 No Invisible System Agency
The system SHALL NOT imply hidden, background, or autonomous actions.

#### Scenario: Allowed explicit no-action statement
- **WHEN** no system action was performed
- **THEN** the system states that no changes were made

#### Scenario: Violation hidden action claim
- **WHEN** the system claims adjustments were made in the background
- **THEN** this requirement is violated

### Requirement: NS-UX-220 Advice Exhaustion Finality
The system SHALL explicitly end advice mode when advice is exhausted and SHALL NOT re-enter advice after closure without a new explicit request.

#### Scenario: Allowed advice termination
- **WHEN** the system reaches the end of advice
- **THEN** it explicitly ends advice mode

#### Scenario: Violation continued advice after closure
- **WHEN** the system continues advising after closure
- **THEN** this requirement is violated
