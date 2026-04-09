# W3 Codex Context Matrix SSOT v1

## Goal
Make Codex runtime readiness deterministic across fixed contexts, while preventing hangs.

## Defaults
- `W3_MATRIX_ENABLE_CODEX_EXEC=0` by default.
- Default run is `NET/AUTH` only and must not invoke `codex exec`.
- `codex exec` probe is optional and runs only when `W3_MATRIX_ENABLE_CODEX_EXEC=1`.

## Timeouts
- Per-probe timeout: `W3_MATRIX_PROBE_TIMEOUT_SEC` (default `8`).
- Optional exec timeout: `W3_MATRIX_CODEX_EXEC_TIMEOUT_SEC` (default `12`).
- Guard global timeout: `W3_MATRIX_GLOBAL_TIMEOUT_SEC` (default `45`).
- Timeout implementation must be portable on macOS and fail closed.

## Contexts
Context matrix runs in this fixed order:
1. `interactive`
2. `env_clean`
3. `launchd_asuser`
4. `tmux_like`

## Per-context checks
Each context records:
- `net_dns` (`PASS|FAIL|TIMEOUT` + `reason`)
- `net_https` (`PASS|FAIL|TIMEOUT` + `reason`)
- `auth` (`PASS|FAIL|TIMEOUT` + `reason`)
- `codex_exec` (`PASS|FAIL|TIMEOUT|SKIP` + `reason`) only when exec probe is enabled

`net_https` accepts reachability statuses `200/201/204/301/302/307/308/401/403`.

## Artifacts
Every run must write:
- `artifacts/codex_env_matrix/<TS_UTC>/matrix.json`
- `artifacts/codex_env_matrix/<TS_UTC>/matrix.summary.txt`
- `artifacts/codex_env_matrix/latest.json`
- `artifacts/codex_env_matrix/latest.summary.txt`

`latest.json` must include:
- `schema=w3_codex_context_matrix_v1`
- `ts_utc`
- `enable_codex_exec`
- `contexts[]`
- `failed_contexts[]`
- `reasons_by_context{}`
- `result=PASS|FAIL`

## Guard behavior
`scripts/guards/w3_codex_context_matrix_guard_v1_run_all.sh` must:
1. Fail closed if tool missing or non-executable.
2. Run matrix tool under global timeout.
3. Verify `latest.json` and `latest.summary.txt` exist.
4. Exit non-zero on any `FAIL|TIMEOUT` and never hang.
5. Emit failure receipt when failing.

## Failure receipt and Policy
On any failure, write:
- `artifacts/codex_env_matrix/failures/<TS_UTC>.json`

Receipt schema:
- `schema=w3_codex_context_matrix_failure_receipt_v1`
- `ts_utc`
- `failed_contexts[]`
- `reasons_by_context{}`
- `latest_json_path`
- `summary_path`
- Policy A fixed fields:
  - `decision=ABORT`
  - `human_required=true`
  - `retry=false`
  - `reason=<first_failure_reason>`
