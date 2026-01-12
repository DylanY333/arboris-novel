# Factory Seal Worker Runbook v1

## Purpose
Process seal requests from the canonical inbox and execute doctor, patch, guards, and seal chain steps.

## Dry Run
```
python3 scripts/tools/mswea_factory_seal_worker_v1.py --factory-root /Users/dylanyeh/Dev/MSWEA-Factory --dry-run
```

## Run Once
```
python3 scripts/tools/mswea_factory_seal_worker_v1.py --factory-root /Users/dylanyeh/Dev/MSWEA-Factory
```

## Inputs
- /Users/dylanyeh/Dev/MSWEA-Factory/decision_inbox/seal_requests/*.ready.json

## Outputs
- /Users/dylanyeh/Dev/MSWEA-Factory/decision_inbox/seal_requests_done/
- /Users/dylanyeh/Dev/MSWEA-Factory/decision_inbox/seal_requests_failed/
- /Users/dylanyeh/Dev/MSWEA-Factory/artifacts/audit/seal_worker_v1.jsonl
