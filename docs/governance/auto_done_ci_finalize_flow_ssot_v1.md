# DONE + CI Finalize Commit Flow — Global Adoption SSOT v1

## Purpose
Freeze the single legal submission flow for automation tasks:
DONE marker → CI finalize commit.

This SSOT:
- forbids agent commits,
- separates "work done" from "history write",
- assigns CI as the single writer,
- removes local permission/index.lock uncertainty.

## Rules
### Scope
Applies to:
- NS-AUTO task series,
- future AUTO/OPS/TOOLING tasks,
- any task where agent MUST NOT commit.

Does not apply retroactively to already-frozen tasks.

### Canonical Flow
[Work Done]
    ↓
[Guard PASS]
    ↓
[.done marker created]
    ↓
[Candidate commit pushed]
    ↓
[CI scope-check]
    ↓
[CI finalize commit]

Candidate commit is a human/automation proposal.
Finalize commit is CI-only and auditable.

### Roles and Responsibilities
Agent/Codex:
- MAY produce code/docs/drafts.
- MUST NOT run git commit/push/merge.

Human:
- MUST run guard and confirm PASS.
- MUST create .done marker.
- MAY push candidate commit (or patch).

CI (single writer):
- MUST read .done markers.
- MUST scope-check changes.
- MUST produce auto(ci): finalize <TASK_ID>.
- MUST NOT touch files outside allowed scope.

### DONE Marker Specification
- Path: artifacts/task_done/<TASK_ID>.done
- Meaning: task completed and guard passed; CI may finalize.
- .done presence is NOT a commit.
- Without .done, CI MUST NOT commit.

### Commit Rules
- Finalize commits MUST be created by CI only.
- Message MUST start with: auto(ci): finalize <TASK_ID>
- Empty finalize commits are allowed when no diff exists, for audit only.

## Enforcement
Governance FAIL if any:
- Agent runs git commit/push/merge.
- CI finalizes without a .done marker.
- Human bypasses CI to create finalize commit.
- Finalize commit includes non-allowed files.

## Examples
Allowed:
- ".done present → CI scope-check → auto(ci): finalize NS-AUTO-003"

Forbidden:
- "Agent committed changes after guard PASS."

