# W3 Trunk Entrypoint SSOT v1

## Single Entrypoint
The only legal W3 execution entrypoint is:
- `scripts/runbooks/w3_trunk_entrypoint_v1.sh`

All projects (Factory, Novel, future repos adopting W3) must start from this runbook.

## Default Strategy
- Human Patch is the default close-loop path.
- Codex remains an optional accelerator.
- Codex failure must fail closed under Policy A:
  - `decision=ABORT`
  - `human_required=true`
  - `retry=false`

## Required Guards Before Execution
Trunk runbook must run before execution stages:
- `scripts/guards/ns_scope_guard_v1_run_all.sh` (WF-005)
- `scripts/guards/w3_progress_reconcile_v1_run_all.sh` (WF-008)
- `scripts/guards/w3_evidence_completeness_gate_v1_run_all.sh` with single-task override (WF-009)

## Expected Trunk Markers
Trunk runbook must print:
- `TRUNK_TASK_ID`
- `TRUNK_L2B_DIR`
- `TRUNK_CONFIRM_OK`
- `TRUNK_PATCH_BYTES`
- `TRUNK_DRAIN_HUMAN_PATCH_REUSE`
- `TRUNK_L3_RESULT`
- `TRUNK_L4_RESULT`
- `TRUNK_DONE_DISPATCH_OK`
- `TRUNK_LOCAL_HANDOFF_PAYLOAD`
- `TRUNK_MAC_B_STATUS_FILE`

## Dependencies
This trunk contract assumes these workflow cards are established:
- WF-005
- WF-008
- WF-009
- WF-013
- WF-014
- WF-017C
- WF-018B
- WF-018C
