# Change: MSWEA Factory v1.2 (Janitor + Daemon)

## Intent
Add Factory v1.2 capabilities for retention cleanup and a local daemon loop.
All behavior is local-only with no GitHub dependency.

## Non-Goals
- No automatic git writes.
- No sudo usage.
- No hidden background actions without logs.

## Risk Controls
- Print-only defaults for janitor cleanup.
- Explicit APPLY flag required for deletions.
- Daemon runs DRY_RUN only and logs every cycle.
