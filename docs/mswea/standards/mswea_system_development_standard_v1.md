# MSWEA System Development Standard v1

## Purpose
Define the standard operating rules for MSWEA system development.

## Roles & Responsibilities
- Architect
- Builder
- Reviewer
- Ops

## Modes
- Interactive Mode
- Autonomous Mode

## Scope / STOP Rules
Any scope violation triggers STOP and handoff.

## Evidence Pack Rules
Evidence Pack MUST follow the Evidence Pack Contract v2.

## Testing/Evidence

### Pytest Invocation Rule (MSWEA)
MSWEA guard scripts that run pytest MUST invoke:
python3 -m pytest -q -o addopts=
to avoid repo-wide pytest.ini addopts from introducing missing-plugin failures.

Failure mode: if pytest fails due to missing plugins from repo-wide addopts, guards must override addopts as above.

## Definition of Done (DoD)
- PASS
- FAIL
- BLOCKED

## Compounding Memory (No Repeat)
Every FAIL produces a prevent-repeat rule written back to policy.

## Change Control
Any contract change MUST follow the approved change process.
