# Factory Delayed Apply Window v1 Runbook

Purpose:
- Gate execution plans with an explicit time window.

Example:
```bash
python3 scripts/tools/mswea_factory_delayed_apply_window_v1.py \
  --factory-root "/absolute/factory" \
  --target-id "demo" \
  --window-start "2024-01-01T00:00:00" \
  --window-end "2024-12-31T23:59:59" \
  --timezone "UTC"
```

Key lines:
- DELAYED_WINDOW_VERSION=v1
- WINDOW_STATUS=OPEN|CLOSED
- PLAN_STATUS=READY|BLOCKED
