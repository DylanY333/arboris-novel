# W3 Codex Runtime Env SSOT v1

## Objective
Harden W3 Codex execution with deterministic runtime checks:
- absolute binary identity
- authentication readiness
- outbound/network readiness
- fail-closed behavior

## Required Inputs
- `CODEX_BIN` must be an absolute path and executable.
- `CODEX_HOME` must be explicit and writable.
- Authentication must be present by one of:
  - `CODEX_API_KEY` (preferred for deterministic automation)
  - `CODEX_HOME/auth.json` non-empty

## Forbidden Runtime
- `~/bin/codex` wrapper in automation paths.

## Guard Contract
Runtime guard script:
- `scripts/guards/w3_codex_runtime_guard_v1_run_all.sh`

Markers:
- `CODEX_BIN_OK`
- `CODEX_HOME_OK`
- `CODEX_AUTH_OK`
- `CODEX_AUTH_SOURCE`
- `NETCHECK_OK`
- `RESULT`

On failure:
- write receipt under `artifacts/codex_env/failures/<TS>.json`
- include Policy A fields:
  - `decision=ABORT`
  - `human_required=true`
  - `retry=false`

## Loop Binding
`scripts/tools/w3_loop_daemon_v1.sh` in `MODE=drain` must:
1. run runtime guard before confirm/codex
2. on guard failure enforce fail-closed:
   - `SKIP_REASON=codex_env_not_ready`
   - `CONFIRM_EXECUTION=no`
   - `CODEX_RUNS=0`
   - `L3_RESULT=SKIP`
   - `L4_RESULT=SKIP`

## Netcheck Semantics
`scripts/tools/w3_codex_netcheck_v1.sh` must classify:
- auth failure: `unauthorized`
- network failures: `dns_failed`, `timeout`, `stream_disconnected`, `curl_failed`
