# TaskCard Renderer SSOT v1 (LOCKED)

Status: FROZEN  
SSOT ID: taskcard_renderer_ssot_v1  
Breaking change: Yes  
Applies to: TaskCard renderer v1 for Task Map v2 tasks

---

## A｜Goal

Freeze the TaskCard Renderer SSOT v1 so later FACTORY-100/101/102 can
mechanically generate executable TaskCards with deterministic A/B/C/D/E sections.
This SSOT defines the input contract, output contract, Research-First gate, and
No-Paste enforcement in machine-checkable form.

## B｜SSOT References

MUST follow these SSOTs and contracts (no substitutions):
- docs/mswea/contracts/codex_taskcard_header_ssot_v1.md
- docs/mswea/contracts/codex_taskcard_execution_ssot_v1.md
- docs/mswea/contracts/factory_guard_exec_policy_v1.md
- docs/mswea/contracts/factory_workspace_hygiene_ssot_v1.md
- docs/mswea/contracts/evidence_pack_contract_v2.md
- docs/mswea/contracts/taskcard_ingest_contract_v1.md
- docs/mswea/contracts/task_state_machine_contract_v1.md
- docs/mswea/contracts/codex_failure_policy_v1.md
- docs/mswea/contracts/codex_job_packet_ssot_v1.md

## C｜Scope Lock

ONLY these files are allowed for FACTORY-099 (no additional paths):
- docs/mswea/contracts/taskcard_renderer_ssot_v1.md
- docs/mswea/research/FACTORY-099.github_search.md
- scripts/guards/factory_099_taskcard_renderer_ssot_v1_run_all.sh

## D｜Research-First Gate

D1｜Queries (verbatim, MUST include all):
- task card schema A B C D E
- agent task spec markdown
- task template renderer
- swe-agent task format OR opencode task schema

D2｜Minimum Evidence (per TaskCard):
- At least 3 repos/instances.
- Each instance MUST include:
  - Repo (owner/name)
  - Key file paths (>=1 path)
  - Evidence clue (CI / runner / task schema usage location)
  - Adopted mapping (fields/sections/validation adopted into this SSOT)

D3｜Limited Raw:
- Raw output is optional but capped at 10 results per query.
- If raw output is omitted, record the cap rule explicitly.

Research evidence for this task is tracked at:
- docs/mswea/research/FACTORY-099.github_search.md

## E｜Evidence Command Pack

Script-only, exit=0 policy (no inline execution):

```bash
set -euo pipefail

git status --porcelain

# tracked research evidence must exist
test -f docs/mswea/research/FACTORY-099.github_search.md
git ls-files docs/mswea/research/FACTORY-099.github_search.md

# guard must PASS
./scripts/guards/factory_099_taskcard_renderer_ssot_v1_run_all.sh

git status --porcelain
```

## Input Contract

Source: `task_registry/overall_task_map_v2.json` tasks[] entry (or an equivalent
Task object with the same fields).

Required fields (MUST read):

| Field | Type | Notes |
| --- | --- | --- |
| task_id | string | Unique task identifier (e.g., FACTORY-099) |
| type | string | Task type (SSOT, IMPL, E2E) |
| title | string | Human title for the TaskCard |
| phase | string | Phase tag (P0, P1, P2, P3) |
| status | string | Registry status (e.g., PLANNED) |
| depends_on | array<string> | Dependency task ids (may be empty) |

Optional renderer extensions (MAY appear on equivalent Task objects):

| Field | Type | Default | Notes |
| --- | --- | --- | --- |
| mode_override | string | derived | Overrides MODE in header if provided |
| scope_lock | array<string> | REQUIRED | Scope Lock block content |
| guard_path | string | REQUIRED | Guard command path for Evidence Pack |
| research_path | string | derived | Defaults to docs/mswea/research/<task_id>.github_search.md |

Derived defaults:
- mode_override default is derived from type (see Output Contract).
- research_path default is `docs/mswea/research/<task_id>.github_search.md`.

If REQUIRED renderer extensions are missing, the renderer MUST stop and emit a
TaskCard FAIL with `REASON_CODE=CODEX_PASTE_REQUEST_FORBIDDEN` only when the
failure was caused by a paste request (see No-Paste Enforcement). Missing scope
or guard data is classified as `MISSING_SCOPE` per taskcard_ingest_contract_v1.

## Output Contract

Output MUST be a TaskCard with the exact structure and order below:

1) TaskCard header block (per codex_taskcard_header_ssot_v1.md)
2) Scope Lock block (per codex_taskcard_header_ssot_v1.md)
3) Sections in order: A｜Goal, B｜Workspace Policy, C｜Scope Lock,
   D｜Evidence Command Pack, E｜Submission Pack

### Header Mapping

| Output Field | Source |
| --- | --- |
| TASK_ID | task_id |
| MODE | mode_override if set, else derived from type |

MODE derivation:
- type=SSOT -> TASKCARD_EXEC_GOV_SSOT
- type=IMPL or type=E2E -> TASKCARD_EXEC_IMPL
- otherwise -> TASKCARD_EXEC_IMPL

### Section Mapping (A/B/C/D/E)

A｜Goal
- `Task`: `<task_id> — <title>`
- `Type`: type
- `Phase`: phase
- `Status`: status
- `Depends on`: comma-joined depends_on, or `none` if empty

B｜Workspace Policy
- MUST restate: scope lock is the only write boundary (codex_taskcard_execution_ssot_v1).
- MUST list workspace hygiene rules (factory_workspace_hygiene_ssot_v1).
- MUST include guard exec-bit rules if any guard script is in scope
  (factory_guard_exec_policy_v1).

C｜Scope Lock
- MUST repeat the Scope Lock block paths verbatim.
- MUST NOT infer paths outside the Scope Lock block.

D｜Evidence Command Pack
- MUST be script-only and start with `set -euo pipefail`.
- MUST include the guard command from guard_path.
- MUST include evidence checks required by evidence_pack_contract_v2.md.

E｜Submission Pack
- MUST include the four evidence pack artifacts:
  - changes.cached.patch
  - evidence.stdout
  - status.json
  - handoff.json

### Output Defaults

- depends_on empty -> `Depends on: none`.
- If mode_override missing, use MODE derivation rules.
- research_path default is used in D｜Evidence Command Pack when present.

## Reference Mapping

This SSOT MUST bind its rules to the tracked research evidence:
- docs/mswea/research/FACTORY-099.github_search.md

Reference mapping table (sample fields that MUST be covered in research):

| SSOT Field/Rule | Research Evidence (Repo + Path) | Adopted Mapping |
| --- | --- | --- |
| A/B/C/D/E sectionization | (from research) | Section ordering + fixed headings |
| Task spec schema fields | (from research) | Field list used in Input Contract |
| Evidence/runner usage | (from research) | Evidence Command Pack requirements |

## Generation Policy Reference (Append-only)

TaskCard renderer MUST explicitly acknowledge and reference the TaskCard
generation policy v2. This reference is REQUIRED and MUST remain append-only.

Canonical policy path (v2):
- docs/mswea/contracts/taskcard_renderer_generation_policy_v2.md

Required blocks and gates (tokens MUST appear):
- PM_BACKLOG_SIGNAL_BLOCK
- TASKMAP_RECONCILIATION
- ./scripts/guards/mswea_taskmap_reconciliation_v1_run_all.sh
- docs/mswea/evidence/taskmap_reconciliation_v1.json

## No-Paste Enforcement (v1)

If Codex asks the user to paste any file or stdout output, the TaskCard MUST
immediately FAIL with:

REASON_CODE=CODEX_PASTE_REQUEST_FORBIDDEN

Rules:
- Do not request paste for files, logs, or command output.
- On violation, emit only the reason code and stop (codex_failure_policy_v1).
- Machine-readable trigger for FACTORY-100 fix-job emitter:
  - reason_code == CODEX_PASTE_REQUEST_FORBIDDEN
  - fail_class == NO_PASTE_VIOLATION
