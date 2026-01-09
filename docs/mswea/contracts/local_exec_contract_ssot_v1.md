# Local Executor Contract SSOT v1

## Inbox Layout
- `artifacts/mswea/local_exec/inbox/`
- `artifacts/mswea/local_exec/applied/`
- `artifacts/mswea/local_exec/failed/`
- `artifacts/mswea/local_exec/lock/`
- `artifacts/mswea/local_exec/audit_v1.jsonl`

## Manifest Schema
Each inbox item uses:
- `id` (string)
- `task_id` (string)
- `patch_path` (string, relative to inbox)
- `target_branch` (string, default `task/next`)
- `merge_chain` (bool)
- `tag_name` (optional string)
- `commit_message` (string)
- `created_ts` (optional string)

## Locking
- Executor MUST acquire a lock under `artifacts/mswea/local_exec/lock/`.
- If lock is present, executor MUST emit BLOCKED and exit without processing.

## Execution Steps
1. Acquire lock.
2. Checkout `target_branch` on the Git Station clone.
3. `git apply --index` the patch.
4. Commit with `commit_message`.
5. If `merge_chain=true`, merge `task/next` -> `ci/finalized` -> `main`.
6. If `tag_name` present, create annotated tag.
7. Push to configured remote.

## Audit Schema
Append-only JSONL. Each entry MUST include:
- `schema_version` (string: `local_exec_audit_v1`)
- `id`
- `task_id`
- `mode` (DRY_RUN|APPLY)
- `result` (PASS|FAIL|BLOCKED)
- `command` (string)
- `ts_utc` (optional)
- `notes` (optional)

## Failure Semantics
- Git write permission failures MUST be reported as BLOCKED (not FAIL).
- `NEXT_STEP=run_git_write_fix_pack_v1` MUST be printed on BLOCKED.
