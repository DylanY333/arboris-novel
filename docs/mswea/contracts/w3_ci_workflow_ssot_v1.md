# W3 CI Workflow SSOT v1 (Interactive Codex + Human Confirm)
> SSOT ID: w3_ci_workflow_ssot_v1
> Task: W3-WF-012
> Owner: MAC_A
> Round: 3

## 0. Scope Lock

- This card is governance-only.
- This SSOT defines workflow contract and evidence bindings only.
- No execution script is modified by this task.

## 1. Execution Mode Lock

Current execution mode:
- Codex: `interactive` (Human Confirm mandatory)
- Full-auto CLI: `pending` (not enabled)

Hard rules:
- Human Confirm is a required stage before Codex execution.
- Missing/expired confirm receipt blocks Codex stage.
- Full-auto path cannot be treated as active route in this SSOT.

## 2. Stage Graph (Fixed Order)

1. Plane Snapshot (MAC_B)
2. State Promotion
3. Spec Ready Puller
4. MAC_A Fetch Queue
5. L2B Prepare
6. Prompt Audit Gate
7. Human Confirm (mandatory)
8. Codex Exec (interactive)
9. Gates g0–g3
10. L3 Apply
11. Seal Emit
12. MAC_B Writeback -> Done (Sealed)

## 3. Stage Contracts (Input / Output / Evidence)

### Stage 1: Plane Snapshot (MAC_B)
- Input:
  - Plane issue states on MAC_B.
- Output:
  - Snapshot batch JSON for W3 queue handoff.
- Evidence:
  - `~/plane_import/outbox/w3_spec_ready_queue.<UTC>.json`
  - `~/plane_import/inbox/taskcards_batch.<UTC>.json`

### Stage 2: State Promotion
- Input:
  - Plane snapshot batch.
  - Task registry source.
- Output:
  - Promoted task state entries for W3 route eligibility.
- Evidence:
  - `task_registry/overall_task_map_v2.json`
  - `docs/mswea/contracts/w3_router_policy_ssot_v1.md`

### Stage 3: Spec Ready Puller
- Input:
  - `docs/mswea/contracts/plane_pipeline_endpoints_ssot_v1.md`
  - `docs/mswea/contracts/w3_router_policy_ssot_v1.md`
  - Plane API or offline pull source.
- Output:
  - Local spec-only queue records.
- Evidence:
  - `artifacts/w3_queue/spec_only/*.json`
  - Command markers: `PULLER_RUN=OK`, `RESULT=PASS`

### Stage 4: MAC_A Fetch Queue
- Input:
  - `~/plane_import/outbox/w3_spec_ready_queue.<UTC>.json` (fetched to MAC_A) or local spec-only queue JSON.
- Output:
  - Runtime queue item records for daemon consumption.
- Evidence:
  - `artifacts/w3_queue/spec_only/w3_spec_ready_queue.<UTC>.json`
  - `artifacts/w3_queue/runtime/<TASK_ID>/<UTC>.item.json`

### Stage 5: L2B Prepare
- Input:
  - Runtime queue item.
  - `TASK_ID`, `PLANE_WID`, `STATE_NAME`, `LABELS`.
- Output:
  - L2B work dir + prompt + meta.
- Evidence:
  - `artifacts/w3_l2b/<TASK_ID>/<UTC>/prompt.txt`
  - `artifacts/w3_l2b/<TASK_ID>/<UTC>/meta.json`
  - Command markers: `L2B_PREP_OK=true`, `RESULT=PASS`

### Stage 6: Prompt Audit Gate
- Input:
  - `artifacts/w3_l2b/<TASK_ID>/<UTC>/prompt.txt`
  - `artifacts/w3_l2b/<TASK_ID>/<UTC>/meta.json`
- Output:
  - Audit decision (`PASS`/`FAIL`) for prompt execution eligibility.
- Evidence:
  - Gate command output markers from `scripts/guards/w3_prompt_audit_gate_003_v1_run_all.sh`:
    - `RESULT=PASS` for pass path
    - `RESULT=FAIL reason=*` for fail path
  - Associated L2B evidence anchor:
    - `artifacts/w3_l2b/<TASK_ID>/<UTC>/meta.json`

### Stage 7: Human Confirm (mandatory)
- Input:
  - L2B dir (`prompt/meta/repo`).
  - Human approval decision.
- Output:
  - Confirm receipt and scoped patch bundle.
- Evidence:
  - `artifacts/w3_l2b/<TASK_ID>/<UTC>/confirm.receipt.json`
  - `artifacts/w3_l2b/<TASK_ID>/<UTC>/proposed.patch`
  - `artifacts/w3_l2b/<TASK_ID>/<UTC>/changed_files.txt`

### Stage 8: Codex Exec (interactive)
- Input:
  - Valid confirm receipt from Stage 7.
  - Prompt + worktree repo.
- Output:
  - Codex run artifacts and candidate patch.
- Evidence:
  - `artifacts/w3_l2b/<TASK_ID>/<UTC>/codex.invocation.txt`
  - `artifacts/w3_l2b/<TASK_ID>/<UTC>/codex.exitcode.txt`
  - `artifacts/w3_l2b/<TASK_ID>/<UTC>/codex.last_message.txt`
  - `artifacts/w3_l2b/<TASK_ID>/<UTC>/proposed.patch`
  - `artifacts/w3_l2b/<TASK_ID>/<UTC>/exec.meta.json`

### Stage 9: Gates g0–g3
- Input:
  - Post-Codex patch candidate.
- Output:
  - Gate pass or deterministic failure receipts.
- Evidence:
  - `artifacts/w3_l3/<TASK_ID>/<UTC>/gates.stdout.txt`
  - `artifacts/wave2_gates/g2_failures/*.json`
  - `artifacts/wave2_gates/g3_failures/*.json`
  - Required gate commands:
    - `bash scripts/dev/wave2_gates.sh g0`
    - `bash scripts/dev/wave2_gates.sh g1`
    - Optional in full gates mode: `g2`, `g3`

### Stage 10: L3 Apply
- Input:
  - `artifacts/w3_l2b/<TASK_ID>/<UTC>/proposed.patch`
  - `artifacts/w3_l2b/<TASK_ID>/<UTC>/exec.meta.json`
- Output:
  - Applied branch, commit, payload for writeback.
- Evidence:
  - `artifacts/w3_l3/<TASK_ID>/<UTC>/apply.stdout.txt`
  - `artifacts/w3_l3/<TASK_ID>/<UTC>/apply.stderr.txt`
  - `artifacts/w3_l3/<TASK_ID>/<UTC>/apply.exitcode.txt`
  - `artifacts/w3_l3/<TASK_ID>/<UTC>/commit_sha.txt`
  - `artifacts/w3_l3/<TASK_ID>/<UTC>/payload.json`
  - `artifacts/w3_l3/<TASK_ID>/<UTC>/result.txt`

### Stage 11: Seal Emit
- Input:
  - L3 payload + commit metadata + guard pass markers.
- Output:
  - Sealed writeback payload JSON.
- Evidence:
  - `artifacts/w3_seal_writebacks/w3_seal_writebacks.<TASK_ID>.<UTC>.json`
  - Optional delivery marker:
    - `LOCAL_SHA256=*`
    - `RESULT=PASS delivered=true`

### Stage 12: MAC_B Writeback -> Done (Sealed)
- Input:
  - `artifacts/w3_l3/<TASK_ID>/<UTC>/payload.json` or seal payload.
- Output:
  - Plane state writeback completion markers.
- Evidence:
  - `artifacts/w3_l4/<TASK_ID>/<UTC>/writeback.stdout.txt`
  - `artifacts/w3_l4/<TASK_ID>/<UTC>/writeback.stderr.txt`
  - `artifacts/w3_l4/<TASK_ID>/<UTC>/writeback.exitcode.txt`
  - `artifacts/w3_l4/<TASK_ID>/<UTC>/result.txt`
  - Required success markers in stdout:
    - `WRITEBACK_OK=true`
    - `IDEMPOTENCY_RESULT=PASS`
    - `DRIFT_FOUND=0`

## 4. Failure Routing (Policy A)

- `unknown` -> `ABORT + HUMAN_REQUIRED`
- `rate_limit` -> `RETRY (cooldown)`
- `gate_fail` -> `ABORT + receipt`
- `missing_confirm` -> `SKIP`

Routing invariants:
- Failures are task-isolated.
- No failure may bypass Human Confirm boundary.
- No failure may silently advance to writeback.

## 5. Reconcile Model

State model across registry, mapping, and artifacts:

| State | Condition |
| --- | --- |
| `REGISTERED` | Task exists in `task_registry/overall_task_map_v2.json` (or authoritative task registry file) |
| `MAPPED` | Task key exists in `docs/mswea/contracts/plane_wid_map_w3_v1.md` |
| `EXECUTED` | `artifacts/w3_l2b/<TASK_ID>/<UTC>/` exists with execution attempt artifacts |
| `EVIDENCE_COMPLETE` | At least one `<UTC>` dir contains all of: `confirm.receipt.json`, `codex.exitcode.txt`, `codex.last_message.txt`, `proposed.patch` |

Reconcile contract:
- `REGISTERED` and `MAPPED` are governance prerequisites.
- `EXECUTED` without `EVIDENCE_COMPLETE` is non-compliant and cannot seal.
- `Done (Sealed)` requires `EVIDENCE_COMPLETE` plus writeback success markers.

## 6. Guard-Ready Validation Fields

The following fields are mandatory for machine validation in a future guard:
- `mode.codex = interactive`
- `mode.human_confirm = mandatory`
- `mode.full_auto_cli = pending`
- `stages.count = 12`
- `failure_policy = Policy A`
- `reconcile.states = [REGISTERED, MAPPED, EXECUTED, EVIDENCE_COMPLETE]`

## Scope Enforcement

All governance scans MUST:
- Use `ns_scope_filter_v1.sh`
- Fail closed on excluded path detection

Excluded paths:
- `artifacts/`
- `sandbox_repo/`
- `.tmp_repo_*/`
- `_trash_dupes/`
- `.git/`

## 7. Non-Goals

- This SSOT does not enable full-auto execution.
- This SSOT does not change daemon logic or gate scripts.
- This SSOT does not modify Plane token/writeback ownership boundaries (MAC_B-only writeback remains in effect).
