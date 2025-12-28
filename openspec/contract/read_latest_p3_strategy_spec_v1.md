# Read-Latest P3 Strategy Spec v1 (SSOT)

Status: ACTIVE
Owner: Product / Architect
Scope: WritingDesk Read-Latest (P3 Strategy)
Type: Strategy Contract (SSOT)

## Purpose
This document defines the P3 strategy space for Read-Latest behavior. It MUST be used as a gate for any P3 proposal or review.

## Core Principles
- The system MUST inform and MUST NOT decide for the author.
- Suggestions MUST be explicit, visible, and require a user action to take effect.
- Suggestions MUST be explainable in plain language.
- The author MUST remain the final decision maker.

## Allowed (MUST / SHALL)
### Requirement: Suggestion-Only Behavior
The system SHALL only present suggestions and SHALL NOT alter selection without an explicit user action.

#### Scenario: Suggestion display
- **WHEN** the system detects a newer snapshot
- **THEN** it SHALL show a suggestion with an explicit action

### Requirement: Explainable Reasoning
Every suggestion MUST include a human-readable reason.

#### Scenario: Explanation
- **WHEN** a suggestion is shown
- **THEN** the reason MUST be visible to the user

### Requirement: Reversible Choice
The user MUST be able to ignore or dismiss a suggestion without side effects.

#### Scenario: Dismissal
- **WHEN** the user dismisses a suggestion
- **THEN** no selection change occurs

## Discouraged (MUST NOT)
### Requirement: Implicit Pressure
The system MUST NOT use coercive or urgent language.

#### Scenario: Copy review
- **WHEN** suggestion copy is displayed
- **THEN** it MUST NOT contain urgency or mandate wording

### Requirement: Hidden State Shifts
The system MUST NOT change view state without explicit user action.

#### Scenario: Background update
- **WHEN** background data changes
- **THEN** view state MUST remain under user control

## Forbidden (MUST NOT)
### Requirement: Auto-Switching
The system MUST NOT auto-switch snapshots.

#### Scenario: Auto mode
- **WHEN** auto mode is enabled
- **THEN** it MUST still require explicit user action to switch

### Requirement: Recommendation Ranking
The system MUST NOT rank or score snapshots.

#### Scenario: Ordering
- **WHEN** snapshots are presented
- **THEN** no ranking or scoring MUST be shown or implied
