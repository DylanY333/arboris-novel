# Task State Machine Contract v1

## States
- QUEUED
- RUNNING
- PASS
- FAIL
- BLOCKED
- NEEDS_REVIEW
- ABORTED

## Transitions
- QUEUED -> RUNNING
- RUNNING -> PASS | FAIL | BLOCKED | NEEDS_REVIEW | ABORTED
- BLOCKED -> RUNNING | ABORTED | NEEDS_REVIEW
- FAIL -> NEEDS_REVIEW | ABORTED
- NEEDS_REVIEW -> RUNNING | ABORTED

## BLOCKED Classification
- missing_permissions
- external_dependency
- conflict
- uncertainty
- resource_exhausted

## Terminal Artifacts
- FAIL MUST include handoff.json with blockers and next_steps
- BLOCKED MUST include handoff.json with blockers and next_steps
