# W3 Evidence Completeness Gate SSOT v1
> SSOT ID: w3_evidence_completeness_gate_ssot_v1

## Purpose

Define a fail-closed evidence gate that validates required L2B evidence for executed tasks,
including Human Patch evidence source.

## Inputs

- `artifacts/reconcile/reconcile.report.json` (from WF-008)
- Optional env overrides:
  - `W3_EVIDENCE_GATE_TASKS="A,B,C"` (restrict check set)
  - `W3_EVIDENCE_GATE_SKIP="X,Y"` (skip subset)

## Required Evidence Per Task

For each gated task (default: `runs > 0` in reconcile details), latest L2B run follows one of
these pass paths:

- `human_patch` path (priority):
  - `confirm.receipt.json`
  - `human_patch.receipt.json` with `ok=true` and valid task/path/timestamp
  - `proposed.patch` exists and `bytes > 0`
- `codex` path (fallback when no human patch receipt):
  - `confirm.receipt.json`
  - `codex.exitcode.txt` with value `0`
  - `codex.last_message.txt` exists
  - `proposed.patch` exists and `bytes > 0`

If `human_patch.receipt.json` exists but is invalid/expired/patch mismatch, gate must FAIL
(no fallback to codex path).

## Outputs

- PASS path:
  - stdout markers:
    - `CHECKED_COUNT=...`
    - `FAILED_COUNT=0`
    - `SKIPPED_COUNT=...`
    - `EVIDENCE_GATE=PASS`
    - `RESULT=PASS`
- FAIL path:
  - stdout marker:
    - `RESULT=FAIL reason=evidence_incomplete`
  - receipt:
    - `artifacts/w3_evidence_gate/failures/<UTC>.json`
  - stdout per-task marker includes:
    - `EVIDENCE_SOURCE=human_patch|codex|none`

## Failure Receipt Schema (minimum)

- `gate_id`
- `ts_utc`
- `failed_task_ids[]`
- `missing_files_by_task{task_id:[...]}`
- `evidence_source_by_task{task_id:"human_patch|codex|none"}`
- `checked_count`
- `failed_count`
- `skipped_count`
- `reconcile_baseline_ts`

## Stop Rules

- Missing reconcile report -> FAIL
- Gate FAIL without receipt -> FAIL
- Gate PASS with `CHECKED_COUNT=0` -> FAIL
