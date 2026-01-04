# Multi-Task Coordination Schema v1

## Schema Fields
- parallel_groups
- mutex_groups
- dependencies
- priority
- timeout_policy

## Example (YAML)
```yaml
parallel_groups:
  - [task-a, task-b]
mutex_groups:
  - [task-c, task-d]
dependencies:
  task-e: [task-a]
priority:
  task-a: 1
  task-b: 2
timeout_policy:
  default_minutes: 60
  on_timeout: BLOCKED
```

## Scheduling Rules
- mutex_groups are exclusive; do not run in parallel.
- dependencies gate execution; unmet deps block start.
- timeout_policy moves tasks to BLOCKED.
