# Factory Apply Window v2 Runbook

Purpose:
- Gate Local Exec APPLY at station level with explicit allowlists.

Key lines:
- FACTORY_ROOT
- APPLY_WINDOW
- STATION_ALLOWLIST_COUNT
- STATIONS_TARGETED
- PLAN_STATUS

Plan-only example:
```bash
python3 scripts/tools/mswea_factory_apply_window_v2.py \
  --factory-root "/absolute/factory" \
  --project-id "demo" \
  --station-allowlist "station-a"
```

Run APPLY (explicit, still gated):
```bash
APPLY_WINDOW=1 python3 scripts/tools/mswea_factory_apply_window_v2.py \
  --factory-root "/absolute/factory" \
  --project-id "demo" \
  --station-allowlist "station-a" \
  --run-apply
```

Outputs:
- <factory_root>/dashboards/apply_window_plan_v2.json
- <factory_root>/dashboards/apply_window_audit_v2.jsonl
