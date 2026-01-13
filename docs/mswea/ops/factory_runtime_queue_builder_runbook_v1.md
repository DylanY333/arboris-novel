# Factory Runtime Queue Builder v1

This runbook documents the print-only usage for building a runtime queue view
from the factory task registry. It does not execute commands on your behalf.

## Preconditions

- Repo root is the current working directory.
- `python3` is available in PATH.
- `FACTORY_ROOT` is a writable absolute path.

## Command

```
python3 scripts/tools/mswea_factory_runtime_queue_builder_v1.py \
  --factory-root "/abs/factory/root" \
  --next-batch-size 50
```

## Inputs

- Factory runtime registry: `<FACTORY_ROOT>/task_registry/overall_task_map_v2.json`

## Output

- Factory runtime queue: `<FACTORY_ROOT>/task_registry/runtime_queue_v1.json`
- Output JSON keys include: `schema`, `generated_at`, `next_batch_size`, and `candidates`.

## Machine-readable stdout

- `RESULT=PASS|FAIL`
- `REASON_CODE=...`
- `INPUT_PATH=...`
- `OUTPUT_PATH=...`
- `CANDIDATES_TOTAL=...`
- `CANDIDATES_EMITTED=...`

## Failure modes

- `RUNTIME_TASK_REGISTRY_MISSING`: input registry is missing (exit code 2).
- `RUNTIME_TASK_REGISTRY_INVALID`: input registry JSON is invalid (exit code 1).

## Safety

- The tool only writes under `<FACTORY_ROOT>/task_registry/`.
- It never writes `decision_inbox/`, `decision_outbox/`, or any `*.ready.json`.
