# FACTORY-095 E2E Smoke Queue v1 Runbook

## Purpose
Validate the minimal PASS path from 094 to 057, stopping at queue output.

## Scope
- Uses tmp_path as `<FACTORY_ROOT>` in tests.
- Does not execute 059.

## Steps (out-of-band)
1. Ensure branch is `task/next` and workspace is clean.
2. Run the guard:
   - `./scripts/guards/mswea_factory_095_impl_001_v1_run_all.sh`

## Expected stdout markers
- `TASK_ID=FACTORY-095-IMPL-001`
- `POLICY_FACTORY_095_IMPL_001=PASS`
- `exit=0`

## Notes
- The test writes a PASS codex result to `<FACTORY_ROOT>/decision_outbox/codex_results_pass/*.result.json`.
- The approval stub uses `schema_version=human_approval_packet_v1` and `status=APPROVED` to satisfy 094.
- The codex result `task_guard` points at the smoke guard as a stub-only placeholder (not a real seal task guard).
- The test invokes 094 and 057 with explicit `--factory-root`, asserting `*.ready.json` and `*.queued.json` with READY/QUEUED status.
- The test also asserts repo decision_inbox/decision_outbox contents remain unchanged.
