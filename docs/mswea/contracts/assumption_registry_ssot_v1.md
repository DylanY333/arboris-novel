# Assumption Registry SSOT v1

## Purpose
Define how assumptions are recorded, monitored, and handled when broken.

## Required Fields
Each assumption MUST include:
- id: unique identifier
- description: concise statement of the assumption
- evidence_pattern: how to detect the assumption in evidence
- break_condition: what constitutes a break
- on_break: required behavior (STOP + human decision)

## Behavior
- Assumptions MUST be checked during preflight and/or execution.
- Any assumption break MUST result in `BLOCKED_BY_ASSUMPTION_BREAK`.
- Handoff MUST include the assumption record and observed evidence.

## Example (Non-Normative)
- id: A-001
- description: pytest plugin is available
- evidence_pattern: "pytest: error: unrecognized arguments"
- break_condition: plugin missing or addopts rejected
- on_break: STOP and request human decision
