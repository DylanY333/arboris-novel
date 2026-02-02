# Wave2 Evidence Adapter → Wave1 Close-loop (Dry-run) SSOT v1

## Purpose
Convert a W2-04 Codex CLI dry-run evidence directory into a sealed payload JSON compatible with Wave1 close-loop inputs, without executing close-loop tooling.

## Inputs
- W2-04 evidence directory produced by `codex_cli_exec_adapter_dryrun_v1.py`.
- Required files:
  - `exec.stdout.txt`
  - `exec.stderr.txt`
  - `exec.exitcode.txt`
  - `result.json`
  - `job.json`

## Outputs
- A sealed payload JSON (dry-run) written to a caller-provided path.

## Required Payload Fields
- `task_id` (string)
- `dry_run` (`true`)
- `guard_result` (`PASS` if `exec.exitcode.txt` is `0`, else `FAIL`)
- `commit_sha` (`DRYRUN_NO_COMMIT`)
- `stdout_path` (absolute path to `exec.stdout.txt`)
- `diff_summary` (string; may be empty)
- `evidence` (object mapping evidence filenames to absolute paths)
- `created_at_utc` (ISO string)

## Invariants
- Do not call Plane API.
- Do not touch any tokens.
- Do not modify Wave1 close-loop core tools (emit/writeback/idempotency/drift).
- Output must be deterministic for a given evidence directory.

## Integration Notes
This adapter produces a Wave1-compatible dry-run payload that can be consumed by the close-loop pipeline later. It does not invoke any close-loop commands and does not alter repo state.
