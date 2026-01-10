# MSWEA Factory Scheduler Runbook v1

## Purpose
Generate print-only LaunchAgent plist templates and commands for factory healthchecks
and optional weekly reports, without installing anything automatically.

## Command
```bash
python3 scripts/tools/mswea_factory_launchagent_gen_v1.py --factory-root "$HOME/Dev/MSWEA-Factory"
```

## Output Highlights
- Deterministic key lines:
  - `FACTORY_ROOT=...`
  - `PROJECTS_ACTIVE=...`
  - `LAUNCHAGENT_COUNT=...`
  - `PRINT_ONLY=1`
- Per project:
  - `PLIST_NAME`
  - `PLIST_PATH_SUGGESTED`
  - `INSTALL_CMD` / `UNINSTALL_CMD`
  - `EXEC_CMD`
  - `PLIST_CONTENT_BEGIN` / `PLIST_CONTENT_END`

## Install/Uninstall (manual)
The generator only prints commands. It does not run them.
You may copy the plist content into `~/Library/LaunchAgents/<plist>` and then run:
```bash
launchctl load -w ~/Library/LaunchAgents/<plist>
launchctl unload -w ~/Library/LaunchAgents/<plist>
```

## Notes
- Default schedule: healthcheck every 15 minutes.
- Weekly report schedule template: Sunday 09:00.
- Use Terminal.app/iTerm for clean execution (avoid VS Code env injection).
