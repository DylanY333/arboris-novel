# MSWEA Factory Decision Router Runbook v1

## Purpose
Generate suggest-only routing for decision inbox items.

## Command
```bash
python3 scripts/tools/mswea_factory_decision_router_v1.py --factory-root "$HOME/Dev/MSWEA-Factory"
```

## Outputs
- `dashboards/decision_router_v1.md`
- `dashboards/decision_router_v1.json`

## Key Lines
- `FACTORY_ROOT`
- `ROUTER_VERSION=v1`
- `TOTAL_ITEMS`
- `TOP3_COUNT`
- `SUGGEST_ONLY=1`
- `POLICY_ROUTER_V1=PASS`
