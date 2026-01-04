# Handoff Packet Contract v1

## Purpose
Define the minimum handoff packet required when a TaskJob is interrupted or transferred.

## Required Fields (MUST)
- task_id
- job_id
- state
- last_cmd
- stdout_ref
- patch_ref
- blockers
- next_steps

## Field Semantics
- task_id / job_id: stable identifiers for the TaskJob.
- state: current lifecycle state.
- last_cmd: last command executed.
- stdout_ref: path to evidence stdout.
- patch_ref: path to cached patch (may be empty for read-only tasks).
- blockers: list of blocking items; MAY be empty.
- next_steps: at least one concrete action to resume work.

## Example (YAML)
```
task_id: P0-016
job_id: job-20250101-0001
state: BLOCKED
last_cmd: ./scripts/guards/mswea_p0_con_007_v1_run_all.sh
stdout_ref: artifacts/evidence/P0-016.stdout.txt
patch_ref: artifacts/review/P0-016.cached.patch
blockers:
  - missing permission for <resource>
next_steps:
  - request permission
```
