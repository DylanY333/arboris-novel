# W3 Human Patch Reuse Priority SSOT v1 (WF-020)

## Goal
In `MODE=drain`, valid Human Patch reuse is the highest-priority patch source and must be resolved before codex environment guard and Codex execution.

## Reuse Conditions (all required)
Given `task_id`, selector scans `artifacts/w3_l2b/<task_id>/*` in reverse chronological order and picks the latest directory satisfying all checks:

- `human_patch.receipt.json` exists and `ok == true`.
- `human_patch.receipt.json.task_id` equals the selected `task_id`.
- `human_patch.receipt.json.l2b_dir` realpath equals candidate L2B directory realpath.
- `proposed.patch` exists and patch bytes > 0.
- `human_patch.receipt.json.patch_sha256` equals SHA-256 of `proposed.patch`.
- `confirm.receipt.json` exists and indicates confirm success (`ok == true` or `result == PASS`).
- Confirm is not expired; `confirm.receipt.json.expires_at_utc` is mandatory and must be in the future (fail-closed when missing).

## Ordering Constraint
The selector and reuse decision must run before `w3_codex_runtime_guard_v1_run_all.sh` and before Codex invocation.

When reuse is selected:

- `HUMAN_PATCH_REUSE=true`
- `HUMAN_PATCH_REUSE_REASON=ok`
- `PATCH_SOURCE=human_patch`
- `CODEX_ENV_GUARD_OK=skipped`
- `CODEX_ENV_GUARD_REASON=human_patch_reuse`
- `CODEX_RUNS=0`
- `CODEX_EXIT=0`
- `CODEX_PATCH_BYTES>0`
- Must not emit `SKIP_REASON=codex_env_not_ready`

## Stop Knob (`pre_l3`)
`W3_STOP_AFTER_STAGE=pre_l3` is a test/acceptance-only stop knob and is disabled by default.

- Active only when `MODE=drain` and `HUMAN_PATCH_REUSE=true`.
- Behavior: exit before L3/L4/dispatch.
- Required marker: `RESULT=PASS stage_stop=pre_l3`.

## Evidence Markers (Plane/Comment)
The following markers are required for WF-020 evidence:

- `HUMAN_PATCH_REUSE=true`
- `HUMAN_PATCH_REUSE_REASON=ok`
- `PATCH_SOURCE=human_patch`
- `CODEX_ENV_GUARD_OK=skipped`
- `CODEX_ENV_GUARD_REASON=human_patch_reuse`
- `CODEX_RUNS=0`
- `CODEX_EXIT=0`
- `CODEX_PATCH_BYTES=<positive integer>`
- `RESULT=PASS stage_stop=pre_l3` (when stop knob is enabled)
