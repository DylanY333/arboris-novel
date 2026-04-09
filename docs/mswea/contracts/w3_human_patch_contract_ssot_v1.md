# W3 Human Patch Contract SSOT v1

## Goal
Allow interactive/human-produced patch material in L2B to continue W3 flow safely when Codex cannot produce patch output.

## Inputs
Tool: `scripts/tools/w3_human_patch_v1.sh`

Accepted inputs:
- `TASK_ID=<task_id>` (uses latest `artifacts/w3_l2b/<task_id>/<ts>`)
- or `L2B_DIR=<absolute_or_relative_path>`

## Preconditions
- `prompt.txt`, `meta.json`, `repo/` exist inside L2B dir.
- `confirm.receipt.json` exists and is valid.
- Target file comes from `meta.json.target_file`.
- Target file must be inside `scope_lock.allowed_paths` from prompt (default minimum: `docs/`).

## Behavior
- Generates/overwrites `proposed.patch` from:
  - `git -C <repo> diff -- <target_file>`
- Empty diff is fail-closed (`reason=no_diff`).
- Scope violations are fail-closed (`reason=scope_violation`).
- Invalid/expired confirm receipt is fail-closed (`reason=receipt_invalid|expired`).

## Outputs
Always prints markers:
- `HUMAN_PATCH_OK=true|false`
- `HUMAN_PATCH_REASON=...`
- `HUMAN_PATCH_RECEIPT_PATH=...`
- `PATCH_BYTES=...`
- `PATCH_SHA256=...`

Writes `human_patch.receipt.json` with schema `w3_human_patch_receipt_v1`:
- `task_id`
- `l2b_dir` (realpath)
- `target_file`
- `patch_bytes`
- `patch_sha256`
- `confirm_receipt_path`
- `ts_utc`
- `expires_at_utc`
- `ok`
- `reason`

## Loop Reuse Hook
`w3_loop_daemon_v1.sh` may reuse patch when receipt is valid:
- set `HUMAN_PATCH_REUSE=true`
- set `CODEX_RUNS=0`, `CODEX_EXIT=0`, `CODEX_PATCH_BYTES=<receipt.patch_bytes>`
- skip codex execution and continue to L3/L4/Done-Dispatch under existing WF-013/014/015/016 guards.

Invalid/expired receipt must not be reused.
