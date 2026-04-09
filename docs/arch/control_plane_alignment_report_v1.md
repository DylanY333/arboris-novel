# Control Plane Alignment Report v1

Generated: `2026-03-18`

## Verdict
- `PATCH_REQUIRED_ORDERED`
- Current family: `NS-OPS-TASK-ORCHESTRATOR-001-v2`
- Next legal family: `NS-OPS-TASK-STATE-RESUME-001 alignment patch`

This is not a new family. It is the governance artifact required by `docs/arch/control_plane_execution_order_v1.md`.

## Family Decisions
### 1. `NS-OPS-TASK-STATE-RESUME-001`
- Status: `PATCH_REQUIRED`
- Priority: `FIRST`
- Why:
  - `task_state_manager_v1.py` is still missing.
  - `ns_task_resume_guard_v1.sh` is still missing.
  - Active-task lock behavior has not been delivered as a dedicated family outcome.
  - v2 hardening intentionally did not touch runner core responsibilities, so Resume-family work remains unsealed.

### 2. `NS-OPS-PLANE-TASK-STATE-SYNC-001`
- Status: `PATCH_REQUIRED`
- Priority: `SECOND`
- Why:
  - `scripts/tools/task_state_to_plane_sync_v1.py` now includes token gate, wave gate, and reconcile logic.
  - But there is still no sync-family dedicated doc or sync-family dedicated test artifact.
  - The live happy-path Plane reconcile has not been independently sealed under its own family.

### 3. `NS-SKILL-TO-TASKCARD-001`
- Status: `PATCH_REQUIRED`
- Priority: `THIRD`
- Why:
  - `scripts/tools/ns_skill_to_taskcard_generator_v1.py` now has token gate, wave gate, and `dedupe_key`.
  - But there is still no generator-family dedicated doc or focused family-scoped test file.
  - Output is only indirectly proven through the hardening suite, not through a standalone family seal.

## Locked Order
1. `NS-OPS-TASK-STATE-RESUME-001 alignment patch`
2. `NS-OPS-PLANE-TASK-STATE-SYNC-001 alignment patch`
3. `NS-SKILL-TO-TASKCARD-001 alignment patch`
4. `NS-OPS-AUTOMATION-HARDENING-001`

## Forbidden Now
- Promote or re-enter `NS-OPS-TASK-STATE-RESUME-001` before hardening closeout unlock.
- Promote `NS-OPS-PLANE-TASK-STATE-SYNC-001`.
- Promote `NS-SKILL-TO-TASKCARD-001`.
- Promote `NS-OPS-AUTOMATION-HARDENING-001`.
- Open any new control-plane family.
- Admit generator output into the real queue.
- Start unattended automation.

## Closeout Note
The hardening family already absorbed part of Sync and Generator at the tool layer. That does not remove the need for ordered alignment patches, because those families still lack their own dedicated docs, dedicated tests, and independent seal evidence.
