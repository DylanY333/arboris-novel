# Wave 2 · Codex CLI Execution Adapter Dry-run v1

Status: ACTIVE
Owner: MAC_A_FACTORY
Scope: Wave 2 (PHASE=2), dry-run only

## Purpose
Provide a deterministic adapter that executes Codex CLI in dry-run mode using Wave 2 job contracts, blocks live dispatch when the KillSwitch is ON, and emits evidence compatible with the Wave 1 close-loop pack.

## Input Contract (MUST)
- `--job-path` points to a W2-02 job JSON (typically `data/codex_jobs/<TASK_ID>.job.json`).
- Job MUST contain `gates_v1.commands` for G0–G3 exactly `bash scripts/dev/wave2_gates.sh g{0..3}` and `gates_v1.order == ["G0","G1","G2","G3"]`.
- Job MUST contain `scope_lock.allowed_paths`, `scope_lock.forbidden_paths`, and `scope_lock.expected_outputs` as lists.
- Adapter MUST read the SSOT dispatch policy at `docs/mswea/contracts/wave2_codex_cli_dispatch_policy_ssot_v1.md` and capture the `KillSwitch` value before any execution.
- When KillSwitch=ON: adapter MAY run dry-run only; no write/patch operations are permitted. When KillSwitch=OFF: adapter STILL runs dry-run only.
- Codex CLI command MUST be centralized behind a single configurable variable (env overrides allowed); auto-install of Codex CLI is forbidden.
- Adapter MUST NOT call Plane APIs or require tokens.

## Execution Behavior (MUST)
- If Codex CLI binary is missing, mark `status=FAIL` with `reason=missing_codex_cli` deterministically; do not attempt installation.
- Validations failing (job missing, gates mismatch, scope lock missing) MUST short-circuit execution and surface a deterministic `reason` string.
- Adapter MUST render a deterministic `job_prompt.txt` from the job contract (task_id, role, scope_lock, gates_v1).
- When `W2_DRYRUN_MODE=offline` (or `--offline`), adapter MUST NOT invoke any external CLI and MUST generate proposal artifacts instead.
- Planned actions MUST reflect offline mode via `python3 ...codex_cli_exec_adapter_dryrun_v1.py --offline`.

## Evidence Pack (MUST)
- Output directory: provided `--out-dir` or default `artifacts/codex_dryrun/<task_id>/<timestamp>/`.
- Always materialize (even on failure):
  - `exec.stdout.txt`, `exec.stderr.txt`, `exec.exitcode.txt`
  - `job_prompt.txt`
  - `proposed_diff.patch`, `analysis.txt`, `confidence.json` (offline mode)
  - `job.json` (copy; stub with `error=missing_job_file` when input absent)
  - `result.json` containing `task_id`, `status` (PASS/FAIL), `reason`, `kill_switch`, `job_path`, `codex_prompt_path`, `mode`, `executor`, `writes_repo`, `network_used`, `out_dir`, `command`, `exec_exit_code`, `timestamp`
- Stdout MUST include `EVIDENCE_DIR=<out-dir>` and `RESULT=PASS` or `RESULT=FAIL reason=<...>`.

## Guard Expectations
- Smoke guard `scripts/guards/w2_04_codex_cli_dryrun_smoke_v1_run_all.sh` MUST ensure git status clean before/after, run the adapter on W2-01, validate evidence presence, and propagate `GIT_STATUS_CLEAN=true` plus `RESULT`/`EVIDENCE_DIR` lines. Missing Codex CLI may fail the run but evidence must still exist.

## Forbidden
- Any repo modifications beyond the adapter/guard/doc scope or writing patches.
- Any Plane API calls or token access.
- Switching to live dispatch while KillSwitch=ON or during Wave 2 Phase 2.
