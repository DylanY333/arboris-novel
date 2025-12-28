# Read-Latest P3 to P4 Boundary v1 (SSOT)

Status: ACTIVE
Owner: Product / Architect
Scope: WritingDesk Read-Latest (P3 Strategy)
Type: Phase Boundary (SSOT)

## Boundary Statement
The following behaviors SHALL NOT be proposed or implemented in P3. They are reserved for P4 or later.

## P3 MUST NOT
### Requirement: Automated Decisioning
P3 MUST NOT introduce automated selection or acceptance of snapshots.

#### Scenario: Auto approval
- **WHEN** a new snapshot appears
- **THEN** the system MUST NOT accept it without explicit user action

### Requirement: Persuasion Mechanics
P3 MUST NOT include persuasion or compliance mechanics.

#### Scenario: Suggestion framing
- **WHEN** a suggestion is shown
- **THEN** it MUST NOT attempt to manipulate user choice

### Requirement: Quality Scoring
P3 MUST NOT add scoring, ranking, or quality labels for snapshots.

#### Scenario: UI display
- **WHEN** snapshots are displayed
- **THEN** no quality score or rank MUST be shown

## P4 Gate
Any proposal that includes automated decisioning, persuasion mechanics, or quality scoring SHALL be rejected in P3 and deferred to P4.
