# Factory Guard Exec-Bit Policy v1

## Hard Rules (MUST)

- Glob chmod is FORBIDDEN
- 只允许的模式：
  - chmod +x scripts/guards/mswea_factory_<TASKID>_v*_run_all.sh
- No backfill: do not modify historical guards.

## Scope

- Applies to any change that sets the exec bit for guard scripts.
- Limits chmod to task-scoped files only.

## Rationale

- Avoid large permission diffs that contaminate release gates.

This SSOT forbids mass chmod and freezes guard exec-bit changes to task-scoped files only.
