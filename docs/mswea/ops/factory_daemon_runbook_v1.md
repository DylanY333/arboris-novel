# MSWEA Factory Daemon Runbook v1

## Purpose
Run a local, foreground daemon that refreshes factory healthchecks and performs DRY_RUN actions.

## Command (one-shot)
```bash
python3 scripts/tools/mswea_factory_daemon_v1.py --factory-root "$HOME/Dev/MSWEA-Factory"
```

## Command (loop)
```bash
python3 scripts/tools/mswea_factory_daemon_v1.py \
  --factory-root "$HOME/Dev/MSWEA-Factory" \
  --loop \
  --interval-seconds 900
```

## Behavior
- Always DRY_RUN (no git writes, no APPLY).
- Per active project:
  - Factory healthcheck refresh
  - Local exec DRY_RUN
  - Weekly report if available
- Appends JSONL entries to `dashboards/daemon_log_v1.jsonl`.

## Key Lines
- `DAEMON_MODE=ONESHOT|LOOP`
- `INTERVAL_SECONDS=<n>`
- `PROJECTS_TOTAL=<n>`
- `PROJECTS_ACTIVE=<n>`
- `CYCLE_RESULT=PASS|FAIL|PARTIAL`
