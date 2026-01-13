# Factory Task Registry Sync v1

This runbook documents the print-only usage for syncing the repo task registry
into a factory runtime view. It does not execute commands on your behalf.

## Preconditions

- Repo root is the current working directory.
- `python3` is available in PATH.
- `FACTORY_ROOT` is a writable absolute path.

## Command

```
python3 scripts/tools/mswea_factory_task_registry_sync_v1.py \
  --factory-root "/abs/factory/root"
```

## Inputs

- Repo primary: `task_registry/overall_task_map_v2.json`
- Repo fallback: `task_registry/task_map_v1.json`

## Output

- Factory runtime file: `<FACTORY_ROOT>/task_registry/overall_task_map_v2.json`
- Output JSON keys include: `schema`, `source`, `last_synced`, `execution_policy`, and `tracks` or `tasks`.

## Machine-readable stdout

- `RESULT=PASS|FAIL`
- `REASON_CODE=...`
- `REPO_INPUT_PATH=...`
- `FACTORY_OUTPUT_PATH=...`

## Failure modes

- `REPO_TASK_REGISTRY_MISSING`: both repo inputs are missing (exit code 2).
- `REPO_TASK_REGISTRY_INVALID`: repo input JSON is invalid (exit code 1).

## Safety

- The tool only writes under `<FACTORY_ROOT>/task_registry/`.
- It never writes `decision_inbox/`, `decision_outbox/`, or any `*.ready.json`.
