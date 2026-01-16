# FACTORY-097 E2E Smoke Dashboard v1 Runbook

## Purpose
Validate dashboard v3 generation from stubbed consumer/exec jsonl inputs.

## Scope
- Uses tmp_path as `<FACTORY_ROOT>` in tests.
- Does not execute 059; exec data is stubbed via jsonl.

## Steps (out-of-band)
1. Ensure branch is `task/next` and workspace is clean.
2. Run the guard:
   - `./scripts/guards/mswea_factory_097_impl_001_v1_run_all.sh`

## Expected stdout markers
- `TASK_ID=FACTORY-097-IMPL-001`
- `POLICY_FACTORY_097_IMPL_001=PASS`
- `exit=0`

## Notes
- The test asserts `factory_dashboard_v3.md` and `factory_dashboard_v3.json` are generated.
- The markdown must contain section markers for queue, exec, rejected, failed, and done.
- The test asserts repo decision_inbox/decision_outbox contents remain unchanged.
