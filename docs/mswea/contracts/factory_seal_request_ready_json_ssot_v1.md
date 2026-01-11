# Factory Seal Request Ready JSON SSOT v1

## Purpose
Freeze the only legal seal request input for Factory daemon, including schema, canonical paths, file naming, and recognition rules.

## Canonical Paths (MUST)
- Factory root is defined by runtime parameter: --factory-root <PATH>.
- Seal request inbox (only legal location): "<FACTORY_ROOT>/decision_inbox/seal_requests/"

Any other path (including repo paths or Git Station paths) is INVALID and MUST be ignored.

## File Naming (MUST)
- File name MUST end with ".ready.json".
- request_id MUST match the file base name (without extension).
- Example: FACTORY-032_037_PROP.ready.json => request_id is FACTORY-032_037_PROP.

## JSON Schema (MUST)
Schema: "factory_seal_request_v1"

Required fields:
- schema: string (must be "factory_seal_request_v1")
- request_id: string
- repo: string (e.g., "arboris-novel-v1.1.0-enhanced")
- git_station_root: string (absolute path)
- source_branch: string (default "task/next")
- merge_chain: array[string] (default ["ci/finalized", "main"])
- guards: array[string]

Optional fields:
- tag: object
  - name: string (required if tag present)
  - message: string (required if tag present)
- notes: string

Constraints (MUST):
- git_station_root MUST be an absolute path.
- merge_chain MUST include "ci/finalized" then "main" in that order.
- guards MUST include "./scripts/guards/mswea_gov_preflight_entry_v1_run_all.sh".
- guards entries MUST be repo-root-relative paths that start with "./scripts/guards/".
- If any guard path does not exist, the request MUST be REJECTED with reason_code "schema_invalid_guard_path".

## Daemon Recognition Rules (MUST)

Scan
- Each cycle MUST scan: decision_inbox/seal_requests/*.ready.json

Idempotency
- request_id is the idempotency key.
- If processed/<request_id>.done.json (or equivalent marker) exists, the daemon MUST skip processing.

State transitions
- READY -> QUEUED -> RUNNING -> DONE / FAILED / REJECTED
- REJECTED reason_code MUST include at least:
  - schema_invalid
  - schema_invalid_guard_path
  - schema_invalid_branch_chain
  - preflight_fail
  - apply_window_closed
  - approval_missing
  - idempotent_already_done

Artifacts
- Audit MUST be recorded (refer to existing audit v1 system) and MUST include:
  - request_id
  - timestamp
  - decision (queued/rejected/ran/done/failed)
  - reason_code (when decision is not done)

This SSOT freezes the only legal seal request input for Factory daemon. Any behavior outside this contract is invalid.
