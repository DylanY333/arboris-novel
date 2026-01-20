# TaskMap Reconciliation Gate v1 Runbook

## Purpose
Produce a deterministic reconciliation decision between Task Map tracks and tasks and emit authoritative backlog signals.

## Command (runs preflight first)
```
./scripts/guards/mswea_taskmap_reconciliation_v1_run_all.sh
```

## Inputs
- task_registry/overall_task_map_v2.json

## Output Signals
- AUTHORITATIVE_SOURCE=tracks|tasks
- BACKLOG_TOTAL=<number>
- BACKLOG_BY_TRACK=<json>
- BACKLOG_BY_STATUS=<json>
- REASON=TASKMAP_SCHEMA_MISMATCH (when applicable)

## Evidence
- docs/mswea/evidence/taskmap_reconciliation_v1.json
