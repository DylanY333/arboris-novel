# Change: Local Git Executor v1 (MSWEA Local Exec)

## Why
Repeated git write permission failures interrupt batch work. A local executor isolates all git writes to a dedicated Git Station clone and applies cached patches deterministically.

## What Changes
- Define an SSOT contract for a local executor inbox/manifest/audit.
- Add a local executor tool with DRY-RUN default and opt-in APPLY mode.
- Add a print-only scheduling helper and runbook for local execution.
- Add an enqueue helper to convert cached patches into inbox jobs.

## Impact
- Affected specs: mswea-local-exec (new capability)
- Affected code: scripts/tools/, scripts/guards/, docs/mswea/ops/, artifacts/mswea/local_exec/
