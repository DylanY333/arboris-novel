# Task → CI Consume Contract v1 (SSOT, READ-ONLY)

## Canonical Invoker (MUST)
The only allowed resolver entrypoint is:
- `python scripts/ci/task_to_ci_resolver_v1.py <TASK_ID>`

## Output Schema (MUST)
Resolver output MUST be JSON with keys:
- ci_level
- guards
- pytest_paths
- workflows (optional, if present MUST be list)

## Determinism (MUST)
- The same TaskID MUST yield identical output.

## Non-Bypass (MUST)
- CI/workflow/bot/guard MUST NOT hardcode TaskID → test mapping.
- Consumers MUST NOT parse `task_to_ci_mapping_v1.md` directly; they MUST invoke the resolver.

## Error Handling (MUST)
- Unknown TaskID pattern MUST fail with non-zero exit OR return explicit error JSON.

## References
- Mapping SSOT: `docs/contract/task_to_ci_mapping_v1.md`
