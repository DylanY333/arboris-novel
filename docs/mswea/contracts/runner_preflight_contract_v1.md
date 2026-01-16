# Runner Preflight Contract v1

## Purpose
Define mandatory preflight checks required before any MSWEA execution.

## Required Checks
- Git workspace is writable and not locked.
- Worktree is usable and not in a detached/invalid state.
- Workspace cleanliness meets the allowed ignore policy.
- Python and pytest are available.
- Pytest MUST run with `-o addopts=` as frozen by P1-110.
- Required binaries exist: `rg`, `bash`, `python3`.

## Behavior
- Preflight MUST run before any task execution.
- Any failed check MUST result in `BLOCKED`.
- Preflight failure MUST generate a handoff packet with the failed checks.

## Evidence
- Preflight results MUST be recorded in the runner artifact metadata.
