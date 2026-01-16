# FACTORY-096 E2E Smoke Apply-Intent v1 Runbook

## Purpose
Validate apply-intent handling for approval missing vs approved, stopping at queue output.

## Scope
- Uses tmp_path as `<FACTORY_ROOT>` in tests.
- Does not execute 059.

## Steps (out-of-band)
1. Ensure branch is `task/next` and workspace is clean.
2. Run the guard:
   - `./scripts/guards/mswea_factory_096_impl_001_v1_run_all.sh`

## Expected stdout markers
- `TASK_ID=FACTORY-096-IMPL-001`
- `POLICY_FACTORY_096_IMPL_001=PASS`
- `exit=0`

## Notes
- Case A writes a PASS codex result to `<FACTORY_ROOT>/decision_outbox/codex_results_pass/*.result.json`.
- Case A expects `<FACTORY_ROOT>/decision_inbox/conflicts/<id>/conflict_packet.json` with `schema_version=conflict_packet_v1` and `reason_code=approval_missing`, and must not create `*.ready.json` or `*.queued.json`.
- Case B writes an approved codex result plus an approval stub (`schema_version=human_approval_packet_v1`, `status=APPROVED`).
- Both cases use explicit `--factory-root`, and Case B expects `*.ready.json` then `*.queued.json` with READY/QUEUED status.
- The codex result `task_guard` points at the smoke guard as a stub-only placeholder (not a real seal task guard).
- The test asserts repo decision_inbox/decision_outbox contents remain unchanged.
