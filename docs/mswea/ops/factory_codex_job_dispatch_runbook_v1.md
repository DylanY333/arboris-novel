# Factory Codex Job Dispatch v1

This runbook documents the print-only usage for creating codex job packets
from the runtime queue. It does not execute commands on your behalf.

## Preconditions

- Repo root is the current working directory.
- `python3` is available in PATH.
- `FACTORY_ROOT` is a writable absolute path.

## Command

```
python3 scripts/tools/mswea_factory_codex_job_dispatch_v1.py \
  --factory-root "/abs/factory/root" \
  --next-batch-size 10
```

## Inputs

- Factory runtime queue: `<FACTORY_ROOT>/task_registry/runtime_queue_v1.json`

## Output

- Codex jobs: `<FACTORY_ROOT>/decision_inbox/codex_jobs/<job_id>.json`
- Job JSON keys include: `job_id`, `task_id`, `mode`, `scope_lock`, `required_outputs`.

## Machine-readable stdout

- `RESULT=PASS|FAIL`
- `REASON_CODE=...`
- `QUEUE_PATH=...`
- `OUTPUT_DIR=...`
- `JOBS_WRITTEN=...`
- `JOBS_SKIPPED=...`

## Failure modes

- `RUNTIME_QUEUE_MISSING`: runtime queue is missing (exit code 2).
- `RUNTIME_QUEUE_INVALID`: runtime queue JSON is invalid (exit code 1).

## Safety

- The tool only writes under `<FACTORY_ROOT>/decision_inbox/codex_jobs/`.
- It never writes `decision_outbox/` or any `*.ready.json`.
