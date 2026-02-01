# Wave 2 · Codex CLI Dispatch Policy SSOT v1

- **Owner:** MAC_A_FACTORY  
- **Phase:** Wave 2 (PHASE=2 only)  
- **Purpose:** Single source of truth for how the Factory orchestrator may dispatch work to Codex CLI. Codex CLI is a _builder/executor only_ and MUST NOT decide scope. This document also serves as the canonical kill-switch flag.
- **KillSwitch:** ON  <!-- set to ON to halt all dispatch; see §4 -->

---

```json
{
  "killswitch": "ON",
  "rollback": "OFF"
}
```

## 1. Dispatch Preconditions (all MUST be true before dispatch)
1. **Phase lock:** `PHASE=2`.
2. **Job contract validity:** A Job Contract exists and passes the W2-01 schema validation.
3. **Job artifact location:** Job file exists at `data/codex_jobs/*.job.json` (W2-02 output).
4. **Scope lock:** `allowed_paths`, `forbidden_paths`, and `expected_outputs` are defined for the job.
5. **Fixed entry gates:** Dispatch enters through `wave2_gates.sh` in order `g0 -> g3` only.
6. **Write allowlist guard:** Wave 1 write-allowlist guard passes.
7. **Kill-switch state:** `KillSwitch` (this document) is `OFF`.

If any precondition fails, do not dispatch; route per §6 (WAIT / push reset).

## 2. Dispatch State Machine (minimal, fail-closed)

| State | Location of truth | Description / Evidence | Blocking rule |
| --- | --- | --- | --- |
| IDEA / INPUT | Plane | Taskcard exists on Plane. | Does not block queue. |
| SPEC_READY | Plane | Spec approved on Plane. | Does not block queue. |
| JOB_COMPILED | Evidence (local) | `*.job.json` generated per W2-02. | Does not block queue. |
| DISPATCHED | Evidence (local) | Executor start recorded. | Does not block queue. |
| GATES_RUNNING:G0/G1/G2/G3 | Evidence (executor logs) | Each gate entry/exit logged by `wave2_gates.sh`. | Gate failure blocks only current task; queue continues. |
| DONE_SEALED | Plane (close-loop write-back) | Completion + evidence sealed. | Final state. |
| BLOCKED | Evidence (local + Plane note optional) | Failure routed per §3. Not written to Plane unless required. | Must not block other queued tasks. |

State transitions must be monotonic; no state rewinds except via rollback policy in §5. Evidence-only states are recorded in executor logs or artifacts but are not required to be mirrored to Plane unless downstream automation depends on them.

## 3. Failure Taxonomy & Routing

| Failure class | Default routing |
| --- | --- |
| `compile_error` | Current task -> `BLOCKED`; queue continues. |
| `lint_error` | Current task -> `BLOCKED`; queue continues. |
| `unit_test_fail` | Current task -> `BLOCKED`; queue continues. |
| `integration_test_fail` | Current task -> `BLOCKED`; queue continues. |
| `scope_violation` | Current task -> `BLOCKED`; severity escalated to Factory; queue continues. |
| `missing_evidence` | Current task -> `BLOCKED`; queue continues. |
| `tooling_missing` | Current task -> `BLOCKED`; queue continues. |
| `token_leak` | Set `KillSwitch=ON`; mark current task `BLOCKED`; halt future dispatch until KillSwitch reset. |

Gate-related failures (`g0`–`g3`) follow the same routing: block only the current task; do not stall the global queue.

## 4. Kill-switch (single source of truth)
- **Source:** The `KillSwitch` field at the top of this document.
- **Effect when ON:** No dispatches allowed; only dry-run or full stop of executor. Gates must short-circuit before `g0`.
- **How to enable:** Set `KillSwitch: ON` in this file and commit/publish.
- **How to restore:** Set `KillSwitch: OFF`, commit, and re-run pre-dispatch checks. No other file is needed or allowed.

## 5. Rollback Policy
When rollback is triggered (by governance or `WAIT` per §6):
- Stop Codex CLI dispatch immediately (KillSwitch ON if needed).
- Job compilation (W2-02) may continue to produce `*.job.json`.
- Switch execution back to VSCode extension / manual builder; Codex CLI must not modify repo during rollback.
- Close-loop and evidence collection remain available; use existing Plane mechanisms for sealing.

## 6. WAIT / Push-Reset Clause
Factory may declare **WAIT** (pause Wave 2 dispatch) and return to policy revision when any of the following concrete triggers occur:
1. Preconditions in §1 cannot be satisfied (e.g., missing schema validation evidence).
2. Evidence or stop-rule enforcement cannot be guaranteed for any gate.
3. Scope lock is ambiguous or violated in ways not coverable by `scope_violation` routing.

When WAIT is declared: freeze new dispatches, keep existing tasks in BLOCKED, review/patch policy, then resume by clearing WAIT conditions and (if set) turning KillSwitch OFF.

## 7. Compliance Notes
- Codex CLI acts strictly as executor; scope and prioritization remain with Plane / Factory orchestrator.
- Dispatch must remain non-blocking for the global queue except where KillSwitch is ON.
- All modifications for this policy are confined to this single file per Scope Lock.
