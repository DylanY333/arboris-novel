# Factory 102 Single-Task Auto Loop Runbook v1

## Purpose
Run the FACTORY-102 E2E single-task auto loop: emit a fix job (FACTORY-100),
simulate Codex execution, write receipts (FACTORY-101), and apply deterministic
retry + dead-letter handling.

## Constants
- MAX_RETRY=2 (deterministic, fixed in implementation and guard)

## Inputs
- FAIL results: `<FACTORY_ROOT>/decision_outbox/codex_results_fail/*.result.json`

## Outputs
- Fix-job packet: `<FACTORY_ROOT>/decision_inbox/codex_fix_jobs/<job_id>.json`
- Receipt: `<FACTORY_ROOT>/decision_outbox/receipts/<task_id>.receipt.json`
- Retry records: `<FACTORY_ROOT>/decision_outbox/retry/codex_jobs/<job_id>.attempt_<n>.retry.json`
- Dead-letter record (canonical): `<FACTORY_ROOT>/decision_outbox/dead_letter/codex_jobs/<job_id>.json`

## Command
```bash
python3 scripts/tools/mswea_factory_102_single_task_autoloop_v1.py \
  --factory-root "$FACTORY_ROOT"
```

## Guard
```bash
./scripts/guards/factory_102_single_task_autoloop_v1_run_all.sh
```

## Notes
- Uses FACTORY-100 emitter: `scripts/tools/mswea_factory_fix_job_emitter_v1.py`.
- Uses FACTORY-101 receipt writer: `scripts/tools/mswea_factory_codex_receipt_writer_v1.py`.
- No network access required.
