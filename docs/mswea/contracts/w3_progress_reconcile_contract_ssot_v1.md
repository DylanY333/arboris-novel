# W3 Progress Reconcile Contract SSOT v1
> SSOT ID: w3_progress_reconcile_contract_ssot_v1

## Purpose

Define a deterministic reconcile interface across:
- `task_registry/*.json` (planning/registry)
- `docs/mswea/contracts/plane_wid_map_w3_v1.md` (mapped/WID)
- `artifacts/w3_l2b/**` (execution evidence)

## Outputs

Tool output directory:
- `artifacts/reconcile/`

Required files:
- `artifacts/reconcile/reconcile.report.json`
- `artifacts/reconcile/reconcile.summary.md`

## Required JSON Keys (MUST)

- `artifact_only`
- `wid_only`
- `registry_only`
- `evidence_complete`
- `stats`

## Set Semantics

- `artifact_only`: task IDs with `artifacts/w3_l2b/<TASK_ID>/` evidence but missing from WID map.
- `wid_only`: task IDs present in WID map but without `artifacts/w3_l2b/<TASK_ID>/` evidence.
- `registry_only`: task IDs present in registry inputs but absent from WID map.
- `evidence_complete`: task IDs with all required evidence markers present:
  - `confirm.receipt.json`
  - `codex.exitcode.txt`
  - `codex.last_message.txt`
  - non-empty `proposed.patch`

## Stats Contract

`stats` MUST include:
- `baseline_ts`
- `registry_count`
- `wid_count`
- `artifact_count`
- `artifact_only_count`
- `wid_only_count`
- `registry_only_count`
- `evidence_complete_count`

`baseline_ts` is derived from latest observed run directory timestamp (`YYYYMMDDTHHMMSSZ`) and must be input-deterministic.

## Failure Policy (Fail-Closed)

The reconcile tool MUST return `RESULT=FAIL reason=*` when any required input is missing:
- `task_registry/` directory
- `docs/mswea/contracts/plane_wid_map_w3_v1.md`
- `artifacts/w3_l2b/`

The guard MUST fail if required output files or required JSON keys are missing.
