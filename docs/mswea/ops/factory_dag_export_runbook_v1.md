# Factory DAG Export v1 Runbook

Purpose:
- Export a DAG dependency graph from roadmap snapshots.

Command:
```bash
python3 scripts/tools/mswea_factory_dag_export_v1.py --factory-root "/absolute/factory"
```

Output:
- dashboards/factory_dag_graph_v1.md

Notes:
- Read-only inputs only; no execution is triggered.
