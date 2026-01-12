# Factory Seal Feedback Runbook v1

## Purpose
Generate dashboards and per-request summaries from seal worker audit events.

## Command
```
python3 scripts/tools/mswea_factory_seal_feedback_v1.py --factory-root /Users/dylanyeh/Dev/MSWEA-Factory
```

## Outputs
- /Users/dylanyeh/Dev/MSWEA-Factory/dashboards/factory_seal_status_v1.json
- /Users/dylanyeh/Dev/MSWEA-Factory/dashboards/factory_seal_status_v1.md
- /Users/dylanyeh/Dev/MSWEA-Factory/dashboards/seal_requests/<request_id>.md
