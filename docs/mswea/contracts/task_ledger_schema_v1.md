# Task Ledger Schema v1

The task ledger is an append-only jsonl event log. Each line MUST be one JSON object.

## Schema

schema_version: ledger_event_v1

ledger_event:
  - job_id: string
  - task_id: string
  - event_type: RUN_STARTED | RUN_FINISHED | CLOSEOUT_WRITTEN | POLICY_PACK_WRITTEN | BLOCKED
  - result: PASS | FAIL | BLOCKED | ASSUMPTION_BREAK
  - refs: list[path] (refs must be paths to closeout/policy_pack files)
  - notes: string (optional)
  - ts_utc: string (optional; if present ISO8601)

## Rules

- The ledger is jsonl and append-only.
- schema_version MUST be ledger_event_v1.
- event_type MUST be one of the defined values.
- refs MUST be paths, not URLs.
