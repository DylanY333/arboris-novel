# FACTORY-100 Auto Fix-Job Emitter v1 Runbook

## Purpose
Emit Codex fix-job packets when Factory FAIL results include
`REASON_CODE=CODEX_PASTE_REQUEST_FORBIDDEN`.

## Inputs
- FAIL results: `<FACTORY_ROOT>/decision_outbox/codex_results_fail/*.result.json`

## Outputs
- Fix-job packets (FACTORY-098 schema): `<FACTORY_ROOT>/decision_inbox/codex_jobs/<job_id>.json`

## Command
```bash
python3 scripts/tools/mswea_factory_fix_job_emitter_v1.py --factory-root "$FACTORY_ROOT"
```

## Guard
```bash
./scripts/guards/factory_100_auto_fix_job_emitter_v1_run_all.sh
```
