# Factory Seal Request From Codex Result v1

This runbook documents the print-only usage for converting PASS codex results
into seal requests. It does not execute commands on your behalf.

## Preconditions

- Repo root is the current working directory.
- `python3` is available in PATH.
- `FACTORY_ROOT` is a writable absolute path.
- Approval packets (when required) are under `<FACTORY_ROOT>/dashboards/approvals/`.

## Command

```
python3 scripts/tools/mswea_factory_seal_request_from_codex_result_v1.py \
  --factory-root "/abs/factory/root"
```

## Inputs

- PASS codex results: `<FACTORY_ROOT>/decision_outbox/codex_results_pass/*.result.json`
- Diff or patch path inside each result: `diff_path` or `format_patch_path`

## Output

- Seal requests: `<FACTORY_ROOT>/decision_inbox/seal_requests/<request_id>.ready.json`
- Conflict packets (on failure): `<FACTORY_ROOT>/decision_outbox/conflicts/<request_id>.conflict.json`

## Machine-readable stdout

- `RESULT=PASS|FAIL`
- `REASON_CODE=...`
- `RESULTS_FOUND=...`
- `READY_WRITTEN=...`
- `SKIPPED=...`
- `FAILED=...`

## Failure modes

- `approval_missing`: apply intent requested but no approval packet found.
- `diff_missing`: diff content invalid.
- `result_schema_invalid`: result payload missing required fields.

## Safety

- The tool only writes under `<FACTORY_ROOT>/decision_inbox/` or `<FACTORY_ROOT>/decision_outbox/`.
- It does not perform git merges, patch application, or direct execution.

## Ready payload (stub)

- `schema=factory_seal_request_v1`
- `status=READY`
- `apply_window` set to now..now+24h UTC
- `guards` includes preflight + task guard
- `approvals` includes at least one approved entry
