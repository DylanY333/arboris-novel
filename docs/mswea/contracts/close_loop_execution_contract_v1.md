# Close-loop Execution Contract v1

This contract codifies the close-loop execution flow across MAC_A, MAC_B,
Plane, and evidence return. The statements below are normative and binding.

## Role Boundaries
- MAC_A MUST NOT store or read Plane tokens.
- MAC_B MUST be the only host performing Plane writeback.
- MAC_A MAY trigger MAC_B execution via SSH with a sealed payload.
- MAC_B MUST reject writeback if it detects a non-MAC_B role.

## Sealed Payload Schema (Required Fields)
The sealed payload MUST be JSON and MUST include:
- `task_id` (string)
- `commit_sha` (string)
- `guard_result` (string: PASS|FAIL)
- `evidence.stdout_path` (string)
- `evidence.diff_summary` (string)
- `evidence.timestamp_utc` (string, ISO-8601 UTC)

The payload MUST NOT contain any token or secret material.

## Required Environment Variables
MAC_A and MAC_B tooling MUST require these env values explicitly:
- `PLANE_BASE` (Plane API base URL)
- `PLANE_WORKSPACE_SLUG` (workspace identifier)
- `PLANE_PROJECT` (project name)
- `PLANE_STATE_UUID_INITIAL` (state UUID for initial writeback)
- `PLANE_STATE_UUID_FINAL` (state UUID for final writeback)
- `PLANE_STATE_UUID_BLOCKED` (state UUID for blocked/failure writeback)
- `PLANE_MATCH_TOKEN` (match token or WID to identify a single work item)
- `PLANE_REPO_ROOT` (path to Plane repo on MAC_B)
- `PLANE_OUTPUT_DIR` (output directory for evidence artifacts)

## Required Stdout Keys
The close-loop run MUST emit these stdout keys, per task:
- `CLOSE_LOOP_START`
- `WRITEBACK_OK=true|false`
- `IDEMPOTENCY_RESULT=PASS|FAIL`
- `DRIFT_FOUND=0|1`
- `CLOSE_LOOP_END`

## Failure Routing
- Any failure MUST be routed to `BLOCKED` for that task.
- Failure MUST NOT block processing of other tasks in the same batch.
- The runner MUST emit a handoff record with blockers and next steps.

## Safety Terms
- MAC_A MUST NOT call Plane HTTP endpoints directly (no curl writeback).
- Payloads and stdout MUST NOT include tokens.
- MAC_B MUST read Plane tokens only from its local secure location.
