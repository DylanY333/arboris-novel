# Mini SWE Agent vNext Blueprint v1

## 1) System Intent
Convert TaskCards into isolated TaskJobs with replayable evidence and deterministic handoff.

## 2) Goals / Non-Goals
### Goals
- Deterministic task execution with replayable evidence.
- Safe parallelism via strict isolation and coordination rules.
- Human handoff on uncertainty without silent scope changes.

### Non-Goals
- Autonomous scope expansion.
- Implicit merges or direct repository history mutation.
- Hidden state outside artifacts/evidence paths.

## 3) First Principles
- Isolation: worktree, venv, and cache are per TaskJob.
- Evidence: every decision must be backed by a ONE command stdout.
- State: every task has explicit lifecycle states.
- Adapter: project-specific commands are isolated behind an adapter interface.

## 4) Modes
### Interactive Mode
- Human in the loop.
- Fast iteration with manual judgment.

### Autonomous Mode
- Runner-only.
- Unknowns become BLOCKED with handoff; no silent switch.

## 5) Architecture
- TaskCard intake -> TaskJob queue -> Scheduler -> Worker pool.
- Artifact store writes patch/stdout/status/handoff.
- Adapter provides repo root, guards, and evidence command.

## 6) Definitions
- TaskJob: execution unit derived from a TaskCard.
- Evidence Pack: patch/stdout/status/handoff set for a TaskJob.
- Handoff: minimal state for human resumption.
- State: QUEUED/RUNNING/PASS/FAIL/BLOCKED/NEEDS_REVIEW/ABORTED.

## 7) Risks & Anti-patterns
- No silent scope expansion.
- No hidden state outside artifacts.
- No "best effort" pass without evidence.

## 8) DoD
PASS requires:
- Scope compliant changes.
- Evidence command exit=0 and replayable.
- All artifacts present.
BLOCKED requires:
- Explicit blockers and handoff with next steps.
