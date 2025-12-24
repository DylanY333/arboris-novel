# Change: Automate P0 tag=HEAD retag workflow

## Why
P0 autotest enforces tag=HEAD as SSOT, but normal worklog commits create tag drift. A script-only retag workflow removes manual steps and keeps daily runs trustworthy.

## What Changes
- Add a script-only retag entrypoint that appends an audit line to `docs/worklog/freeze_log.md` and retags configured P0 tags to HEAD.
- Document the retag workflow as the canonical post-freeze step for P0 tag=HEAD compliance.

## Impact
- Affected specs: system
- Affected code: `scripts/release/`, `docs/worklog/freeze_log.md` (append-only)
