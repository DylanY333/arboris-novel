# Close-loop Handoff SOP v1

This SOP describes the operational handoff for Phase 1 close-loop execution.

## Preconditions
- MAC_A has a clean repo workspace and the Phase 1 WID SSOT is present.
- MAC_B has the Plane token at `~/.config/plane/token`.
- SSH connectivity from MAC_A to MAC_B is available.

## Inputs
- `plane_tasks.tsv` on MAC_A with columns:
  - `task_id`
  - `project`
  - `domain`
  - `action` (use `execute`)
- Phase 1 WID SSOT: `docs/mswea/contracts/plane_wid_map_phase1_v1.md`

## Procedure
1. On MAC_A, run `scripts/tools/close_loop/batch_close_loop_v1.sh` with required env:
   - `PLANE_TASKS_PATH`, `PLANE_SSH_HOST`, `PLANE_SSH_USER`, `PLANE_SSH_PORT`
   - `PLANE_BASE`, `PLANE_WORKSPACE_SLUG`, `PLANE_PROJECT`
   - `PLANE_STATE_UUID_INITIAL`, `PLANE_STATE_UUID_FINAL`, `PLANE_STATE_UUID_BLOCKED`
   - `PLANE_REPO_ROOT`
2. MAC_A emits a sealed payload and sends it to MAC_B over SSH.
3. MAC_B runs `scripts/tools/close_loop/mac_b_writeback_wrapper_v1.sh` to:
   - resolve the work item via `PLANE_MATCH_TOKEN`
   - write back the Plane state
   - run idempotency/drift checks
4. MAC_A pulls back evidence artifacts to `/tmp`:
   - `status.json`
   - `handoff.json`
   - `idempotency_report.json`
   - `drift_report.json`

## Evidence
- Guard stdout MUST include: `CLOSE_LOOP_START`, `WRITEBACK_OK=true`,
  `IDEMPOTENCY_RESULT=PASS`, `DRIFT_FOUND=0`, `CLOSE_LOOP_END`.
- Evidence artifacts MUST exist under the `/tmp` evidence directory per task.

## Failure Handling
- Any failure routes the task to `BLOCKED` and emits a handoff record.
- Failures MUST NOT stop remaining tasks in the batch.
