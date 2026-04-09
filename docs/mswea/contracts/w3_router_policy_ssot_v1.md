# W3 Router Policy SSOT v1
> SSOT ID: w3_router_policy_ssot_v1

## I. Router Purpose
Define a deterministic, fail-closed routing policy that maps Plane task states to the only allowed Wave 3 execution path.

## II. Supported Execution Modes
- Spec-only
- L2B (interactive codex)
- L3 Apply
- L4 Close-loop

## III. Plane State → Route Mapping
| Plane State | Route | Executor | Notes |
| --- | --- | --- | --- |
| Spec Ready | Spec-only | Codex CLI | No repo write |
| Ready for L2B | L2B | Human + Codex | Unique human gate |
| L2B Done | L3 | Auto | Patch apply |
| L3 Applied | L4 | Auto | Writeback |
| Blocked | STOP | — | Human decision required |

## IV. Human Intervention Boundary
Only L2B permits human intervention. Any manual action in Spec-only, L3, or L4 is forbidden and must be treated as a policy violation.

## V. Failure Routing Rules
- compile failure → STOP, emit failure receipt, do not advance state
- lint failure → STOP, emit failure receipt, do not advance state
- unit test failure → STOP, emit failure receipt, do not advance state
- integration failure → STOP, emit failure receipt, do not advance state
- writeback failure → STOP, emit failure receipt, do not advance state

Failures must not advance other tasks or bypass routing; each task is isolated.

## VI. KillSwitch & Rollback Interaction
If KillSwitch=ON, the Router must halt all transitions and emit STOP. Rollback requests force STOP regardless of state until cleared.
