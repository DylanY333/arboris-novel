# MSWEA Factory Apply Window Runbook v1

## Purpose
Provide a controlled, explicit gate for Local Exec APPLY with audit output.

## Command (plan-only)
```bash
python3 scripts/tools/mswea_factory_apply_window_v1.py \
  --factory-root "$HOME/Dev/MSWEA-Factory" \
  --project-id "<project_id>" \
  --allowlist "<project_id>"
```

## Command (run apply when gate open)
```bash
APPLY_WINDOW=1 python3 scripts/tools/mswea_factory_apply_window_v1.py \
  --factory-root "$HOME/Dev/MSWEA-Factory" \
  --project-id "<project_id>" \
  --allowlist "<project_id>" \
  --run-apply
```

## Outputs
- `dashboards/apply_window_plan_v1.json`
- `dashboards/apply_window_audit_v1.jsonl`

## Key Lines
- `FACTORY_ROOT`
- `APPLY_WINDOW`
- `PROJECT_ALLOWLIST_COUNT`
- `PLAN_STATUS`
