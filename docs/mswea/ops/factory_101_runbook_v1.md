# Factory 101 Codex CLI Receipt Runbook v1

## Purpose
Write deterministic, crash-safe receipts for executed Codex fix jobs (FACTORY-100 output).

## Inputs
- Job packet: `decision_inbox/codex_fix_jobs/<job_id>.json` (FACTORY-098 schema)
- Execution result JSON (see Example Payload below)

## Command
```
python3 scripts/tools/mswea_factory_codex_receipt_writer_v1.py \
  --factory-root <FACTORY_ROOT> \
  --job-packet <FACTORY_ROOT>/decision_inbox/codex_fix_jobs/<job_id>.json \
  --result-json <RESULT_JSON>
```

## Example Payload (result JSON)
```
{
  "status": "DONE",
  "exit_code": 0,
  "started_at": "2025-01-15T12:30:00Z",
  "finished_at": "2025-01-15T12:31:00Z",
  "artifacts": {
    "stdout": "artifacts/codex_jobs/<job_id>/stdout.txt",
    "patch": "artifacts/codex_jobs/<job_id>/patch.diff"
  }
}
```

## Outputs
- Receipt (atomic write): `decision_outbox/receipts/<task_id>.receipt.json`

## Notes
- Receipt writes use tmp + rename for crash safety.
- `status` must be `DONE` or `FAIL`; failures require `reason_code` in the result JSON.
- `started_at` and `finished_at` must be RFC3339 UTC (`YYYY-MM-DDTHH:MM:SSZ`).
