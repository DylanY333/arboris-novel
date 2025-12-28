# Read-Latest P2 Contract v1 (SSOT)

Status: ACTIVE
Owner: Governance
Scope: WritingDesk Read-Latest (P2)
Type: Contract (SSOT)

## Constitution
Inform, not decide. The system MUST inform the user but MUST NOT decide for the user.

## Requirements

### Requirement: No Auto-Switching
The system MUST NOT auto-switch, auto-merge, or auto-nudge snapshot selection.

#### Scenario: Non-latest selection
- **WHEN** a non-latest snapshot is selected
- **THEN** the system MUST NOT change selection without explicit user action

### Requirement: Explicit Return to Latest
The only allowed automatic recovery action is "Return to Latest", and it MUST require explicit user click.

#### Scenario: User-initiated return
- **WHEN** the user clicks "Return to Latest"
- **THEN** selection changes to the latest snapshot

### Requirement: Non-coercive Language
The system MUST NOT use coercive or urgent language (should/must/recommended/urgency) in user-facing prompts.

#### Scenario: Guidance copy
- **WHEN** guidance copy is shown
- **THEN** the copy MUST avoid urgency or mandate semantics
