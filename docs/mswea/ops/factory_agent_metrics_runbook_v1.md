# Factory Agent Metrics v1 Runbook

Purpose:
- Summarize Agent productivity signals without affecting execution.

Command:
```bash
python3 scripts/tools/mswea_factory_agent_metrics_v1.py --factory-root "/absolute/factory"
```

Outputs:
- dashboards/agent_metrics_v1.md
- dashboards/agent_metrics_v1.json

Key lines:
- DESCRIPTORS_TOTAL
- LINT_FAIL_RATE
- APPROVAL_RATE
- APPLY_READY_COUNT
- APPLY_RAN_COUNT
