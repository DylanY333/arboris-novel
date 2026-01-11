# Factory Seal Executor v1 Runbook

Purpose:
- Execute queued seal requests in Git Station.

Modes:
- DRY_RUN (default): plans and audits without running git
- APPLY: set FACTORY_SEAL_APPLY=1

Command:
```bash
python3 scripts/tools/mswea_factory_seal_exec_v1.py --factory-root "/absolute/factory"
```

Logs:
- artifacts/audit/seal_exec_v1.jsonl
- dashboards/seal_exec_v1.jsonl
