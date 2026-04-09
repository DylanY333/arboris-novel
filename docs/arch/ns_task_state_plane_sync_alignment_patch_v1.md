# NS-OPS-PLANE-TASK-STATE-SYNC-001 Alignment Patch v1

## Purpose
- Turn Plane Sync into a family-scoped, independently verifiable control-plane unit.
- Prove token gate, wave gate, state mapping, and local-versus-Plane reconcile behavior without relying on the hardening suite alone.

## Input Contract
- `task_state.json` is treated as the authoritative cache input after orchestrator-side rebuild or validation.
- Required files:
  - `task_state.json`
  - `proof.md`
  - `run.json`
  - `command.log`
- Missing any required file is fail-closed and must write `plane_sync.ok=false` evidence when possible.

## Alignment Rules
- Direct CLI use without `NS_ORCH_GATE_TOKEN=orchestrator_v2` is invalid.
- `wave_status` must be `READY` or `COMPLETE`.
- Plane state mapping is fixed:
  - `PASS + COMPLETE + seal` -> `Done`
  - `NEEDS_REVIEW` or `verify/evidence` -> `In Review`
  - `BLOCKED` or `TASK_STATUS=BLOCKED` -> `Blocked`
  - otherwise -> `In Progress`
- Successful sync evidence in `run.json` must include:
  - `local_state_hash`
  - `evidence_hash`
  - `plane_state_before`
  - `plane_state_after`
- Reconcile mismatch must fail closed with `plane_local_reconcile_failed`.

## Non-Goals
- No custom Plane fields.
- No batch sync.
- No reverse Plane pull.
- No scheduler or queue admission logic.
