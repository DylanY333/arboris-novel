# Read-Latest P3 Anti-Patterns v1 (SSOT)

Status: ACTIVE
Owner: Product / Architect
Scope: WritingDesk Read-Latest (P3 Strategy)
Type: Anti-Pattern List (SSOT)

## Anti-Patterns (MUST NOT)

### Anti-Pattern: Silent Auto-Switch
The system MUST NOT change selection without a user click.

#### Scenario: Background update
- **WHEN** the index updates
- **THEN** selection MUST NOT change automatically

### Anti-Pattern: Hidden Recommendation
The system MUST NOT imply that a snapshot is better by ranking, scoring, or ordering beyond recency.

#### Scenario: Display
- **WHEN** snapshots are listed
- **THEN** no quality ranking MUST be shown

### Anti-Pattern: Coercive Copy
The system MUST NOT use language that pressures the author to comply.

#### Scenario: Suggestion text
- **WHEN** suggestion copy is shown
- **THEN** it MUST NOT include coercion or urgency

### Anti-Pattern: AI Authority Claims
The system MUST NOT present itself as a superior judge of content.

#### Scenario: Explanation
- **WHEN** the system explains a suggestion
- **THEN** it MUST NOT claim authorial authority

### Anti-Pattern: Background Override
The system MUST NOT override user state after data changes.

#### Scenario: Refresh
- **WHEN** a refresh occurs
- **THEN** it MUST NOT alter the current view without explicit user action
