## ADDED Requirements

### Requirement: NS-UX-213 Advice Enable Switch
The system MUST treat advice as disabled by default and MUST require explicit, time-scoped, and revocable author consent before enabling advice.

#### Scenario: Explicit consent enables advice
- **WHEN** the author provides explicit, time-scoped consent
- **THEN** advice MAY be enabled for that scoped context

#### Scenario: Advice without consent is blocked
- **WHEN** advice output is attempted without explicit consent
- **THEN** the system MUST block the output

### Requirement: NS-UX-214 Advice Scope Contract
The system MUST restrict advice scope to the current paragraph or current question and MUST NOT span multiple paragraphs, chapters, or works.

#### Scenario: Advice limited to current paragraph
- **WHEN** advice is provided for the current paragraph
- **THEN** the system MUST keep the advice within that paragraph only

#### Scenario: Cross-paragraph advice is blocked
- **WHEN** advice spans multiple paragraphs or references other chapters
- **THEN** the system MUST block the output

### Requirement: NS-UX-215 Advice Exhaust & Cooldown
The system MUST enforce an advice usage limit and MUST disable advice when the limit is exhausted until explicit re-enable.

#### Scenario: Advice disables after usage limit
- **WHEN** advice usage reaches the configured limit
- **THEN** advice MUST be disabled and further advice blocked

#### Scenario: Advice without re-enable is blocked
- **WHEN** advice has been exhausted and no re-enable occurs
- **THEN** the system MUST block any advice output
