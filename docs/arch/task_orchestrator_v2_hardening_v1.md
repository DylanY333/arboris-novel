# Task Orchestrator v2 Hardening v1

## Purpose
- Make the orchestrator the only governed CLI control surface for the hardening lane.
- Downgrade `task_state.json` to an evidence-derived cache.
- Make wave readiness machine-checkable across runner, sync, and generator CLI surfaces.

## Single-Entrypoint Rules
- Governed execution is recognized only through CLI surfaces.
- `scripts/tools/mswea_runner_v2.py`, `scripts/tools/task_state_to_plane_sync_v1.py`, and `scripts/tools/ns_skill_to_taskcard_generator_v1.py` must refuse direct CLI use unless:
  - `NS_ORCH_GATE_TOKEN=orchestrator_v2`
  - `NS_ORCH_TASK_ID=<TASK_ID>`
  - `NS_ORCH_MODE=<mode>`
- In-process imports are explicitly out of scope for v2; they are not recognized as a governed execution path.

## State <- Evidence Rules
- `task_state.json` is an evidence-derived cache, not the primary truth.
- Rebuild input is the evidence triplet:
  - `proof.md`
  - `run.json`
  - `command.log`
- Rebuilt state must include:
  - `task_id`
  - `job_id`
  - `state`
  - `current_step`
  - `completed_steps`
  - `last_command`
  - `step_hash`
  - `evidence_hash`
  - `artifact_dir`
  - `blocked_reason`
  - `resume_required`
  - `wave_id`
  - `wave_status`
  - `updated_at`
- If rebuilt state and persisted state differ, the orchestrator must block with:
  - `BLOCKED_REASON=state_evidence_mismatch`
  - `NEXT_ACTION=REBUILD_STATE_ONLY|REGENERATE_EVIDENCE|MANUAL_REVIEW`

## Wave Gate Rules
- Wave ids are fixed:
  - `W0`: `NS-OPS-TASK-ORCHESTRATOR-001-v2 SPEC`
  - `W1`: `NS-OPS-TASK-ORCHESTRATOR-001-v2 IMPL`
  - `W2`: `NS-OPS-TASK-ORCHESTRATOR-001-v2 QA`
  - `W3`: `NS-OPS-TASK-STATE-RESUME-001 alignment patch`
  - `W4`: `NS-OPS-PLANE-TASK-STATE-SYNC-001 alignment patch`
  - `W5`: `NS-SKILL-TO-TASKCARD-001 alignment patch`
  - `W6`: `NS-OPS-AUTOMATION-HARDENING-001`
- Wave status is restricted to:
  - `LOCKED`
  - `READY`
  - `COMPLETE`
- Runner, sync, and generator must refuse execution with `WAVE_GATE_BLOCKED=1` when the current task wave is not `READY` or `COMPLETE`.

## Mode Contracts
- `check`
  - validate or rebuild state
  - report `resume_required|complete|in_progress|blocked`
- `resume`
  - report only
  - never executes the replay command
- `sync`
  - validates state and wave readiness
  - delegates actual writeback to `task_state_to_plane_sync_v1.py`
- `next`
  - decides whether the current wave is complete enough for follow-on governance
  - does not claim tasks or open the next family

## Plane Reconcile Rules
- Sync comment blocks must include:
  - `LOCAL_STATE_HASH`
  - `EVIDENCE_HASH`
  - `PLANE_STATE_BEFORE`
  - `PLANE_STATE_AFTER`
- Sync is invalid unless the post-write Plane state reconciles with the rebuilt local state.

## Non-Goals
- No daemon, scheduler, launchd, or unattended automation.
- No direct queue admission from the generator.
- No custom Plane fields.
- No guarantees for arbitrary in-process imports into MSWEA core.
