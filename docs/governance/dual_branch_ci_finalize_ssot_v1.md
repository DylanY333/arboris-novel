# Dual-Branch Model for CI Finalize — Governance SSOT v1

## Purpose
Freeze a global branch governance rule that separates candidate work from CI finalize writes.

## Rules
### Branch Roles (Frozen)
| Branch | Role | Writer | Purpose |
| --- | --- | --- | --- |
| task/* | Candidate | Human / Agent | Candidate changes, drafts, .done markers |
| ci/finalized | Finalize | CI ONLY | auto(ci): finalize <TASK_ID> commits |
| main | Release | Human | Stable integration |

### Write Rules (Mandatory)
Candidate branch (task/*):
- Human/Agent MAY commit.
- CI MUST NOT finalize or push on task/*.

Finalize branch (ci/finalized):
- Human MUST NOT push.
- Agent MUST NOT push.
- CI is the only writer.
- Only finalize commits allowed: auto(ci): finalize <TASK_ID>

### CI Finalize Behavior
CI MUST:
1) Check out or reset ci/finalized from task/* input.
2) Run scope checks and de-dup finalize (NS-AUTO-P1-030).
3) Push only to ci/finalized.

CI MUST NOT create finalize commits on task/*.

### PR / Merge Strategy (Recommended)
- PR base: main
- PR compare: ci/finalized
- task/* branches may remain as development history and MUST NOT merge directly to main.

## Enforcement
Governance FAIL if any:
- CI finalizes on task/*.
- Human pushes to ci/finalized.
- Finalize commits appear on non-ci/finalized branches.
- CI rebases or rewrites human branches during finalize.

## Examples
Allowed:
- Candidate commits on task/next; CI pushes finalize commits to ci/finalized.

Forbidden:
- auto(ci): finalize <TASK_ID> created on task/next.
