# tag=HEAD Policy v1 (SSOT, READ-ONLY)

## Scope
- Applies ONLY to P0 tasks.
- P0 classification MUST be determined by TaskID/CI level as defined in `docs/contract/task_to_ci_mapping_v1.md`.

## Rules
- For P0 tasks, the required tag MUST point to `HEAD` at completion.
- Non-P0 tasks MUST NOT require tag=HEAD.

## Evidence
- Acceptable evidence for tag=HEAD is the tag reference pointing to the current `HEAD` commit.

## Prohibitions
- Tag requirements MUST NOT be added to non-P0 tasks.

## Cross-Reference
- Task → CI mapping: `docs/contract/task_to_ci_mapping_v1.md`
