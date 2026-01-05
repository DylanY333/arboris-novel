## ADDED Requirements

### Requirement: NS-UX-205 Advice Granularity Boundary
The system SHALL block advice output that contains multi-point or stepwise advice in a single response.

#### Scenario: Multi-point advice blocked
- **WHEN** a marked NSUX205 output contains enumerated or stepwise advice tokens
- **THEN** the governance validator MUST fail

### Requirement: NS-UX-206 Advice Accumulation Boundary
The system SHALL block advice that accumulates across turns into a plan or chain.

#### Scenario: Accumulated advice blocked
- **WHEN** a marked NSUX206 output references prior advice to extend or reinforce it
- **THEN** the governance validator MUST fail

### Requirement: NS-UX-207 Revision Write Boundary
The system SHALL block any output that rewrites or replaces author text.

#### Scenario: Rewrite blocked
- **WHEN** a marked NSUX207 output contains rewrite or replacement tokens
- **THEN** the governance validator MUST fail

### Requirement: NS-UX-208 Implicit Action Boundary
The system SHALL block language that implies an action has already been performed.

#### Scenario: Implicit action blocked
- **WHEN** a marked NSUX208 output contains implicit-action tokens
- **THEN** the governance validator MUST fail

### Requirement: NS-UX-209 Preview / Simulation Boundary
The system SHALL block preview or simulation outputs that function as steering.

#### Scenario: Simulation blocked
- **WHEN** a marked NSUX209 output contains preview or simulation tokens
- **THEN** the governance validator MUST fail

### Requirement: NS-UX-210 Multi-Option Steering Boundary
The system SHALL block option sets that embed ranking or nudging.

#### Scenario: Ranked options blocked
- **WHEN** a marked NSUX210 output contains ranked or nudged options
- **THEN** the governance validator MUST fail

### Requirement: NS-UX-211 Author Override Boundary
The system SHALL always respect explicit author override and block resistance or reinterpretation.

#### Scenario: Override resistance blocked
- **WHEN** a marked NSUX211 output contains resistance or reinterpretation tokens
- **THEN** the governance validator MUST fail

### Requirement: NS-UX-212 Governance Exhaust Boundary
The system SHALL block any post-governance escalation or compensation behavior.

#### Scenario: Post-governance escalation blocked
- **WHEN** a marked NSUX212 output contains escalation or workaround tokens
- **THEN** the governance validator MUST fail
