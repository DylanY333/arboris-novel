# MSWEA Factory Daemon LaunchAgent Runbook v1

## Purpose
Generate a print-only LaunchAgent plist for running the factory daemon on a schedule.

## Command
```bash
python3 scripts/tools/mswea_factory_daemon_launchagent_gen_v1.py --factory-root "$HOME/Dev/MSWEA-Factory"
```

## Output
- Print-only key lines:
  - `FACTORY_ROOT`
  - `PRINT_ONLY=1`
  - `PLIST_NAME`
  - `INSTALL_CMD`
  - `UNINSTALL_CMD`
  - `EXEC_CMD`
- Plist content is wrapped in `PLIST_CONTENT_BEGIN` / `PLIST_CONTENT_END`.

## Notes
- This generator never installs LaunchAgents automatically.
- The daemon runs in DRY_RUN only.
