# Blocked Taxonomy v1

## Purpose
Provide a fixed classification system for blocked execution outcomes and required handoff fields.

## Taxonomy
### BLOCKED_BY_PERMISSION
- Condition: missing write/execute permission, sandbox/EDR restriction, or approval required.
- Handoff fields: resource, required permission, suggested resolution.

### BLOCKED_BY_MISSING_DEP
- Condition: required binary/library/tooling not present.
- Handoff fields: dependency name, expected version, install hint.

### BLOCKED_BY_ENV_DRIFT
- Condition: environment mismatch (path, config, runtime versions) versus expected baseline.
- Handoff fields: expected state, observed state, impact.

### BLOCKED_BY_SCOPE_VIOLATION
- Condition: requested action exceeds allowed scope or policy boundary.
- Handoff fields: requested action, violated policy, justification for escalation.

### BLOCKED_BY_ASSUMPTION_BREAK
- Condition: declared assumption fails.
- Handoff fields: assumption id, observed evidence, required decision.

### BLOCKED_BY_HUMAN_DECISION
- Condition: explicit human stop or deferral.
- Handoff fields: decision owner, decision summary, next action.
