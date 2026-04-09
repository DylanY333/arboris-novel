# NS-OPS-TASK-STATE-RESUME-001 Alignment Patch v1

## Purpose
- Restore the missing Resume-family deliverables after v2 hardening.
- Add a dedicated task-state manager for in-flight resume control.
- Add a resume guard that blocks new task starts when another task still requires resume.
- Align the runner CLI wrapper with orchestrator token gating and resume-aware blocking.

## Deliverables
- `scripts/tools/task_state_manager_v1.py`
- `scripts/guards/ns_task_resume_guard_v1.sh`
- `backend/tests/tools/test_ns_task_state_resume_alignment_v1.py`
- `scripts/tools/mswea_runner_v2.py` alignment updates

## Alignment Rules
- `task_state.json` remains a cache, not the primary truth.
- `task_state_manager_v1.py` is allowed to write provisional in-flight cache state before evidence exists.
- Once the evidence triplet exists, orchestrator-side rebuild remains the higher-priority truth path.
- `ns_task_resume_guard_v1.sh` may block a new task, but it must allow the same task to continue its own resume path.

## Non-Goals
- No auto-resume execution.
- No scheduler or daemon.
- No Plane writeback changes.
- No generator or queue admission changes.
