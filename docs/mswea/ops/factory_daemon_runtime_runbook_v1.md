# Factory Daemon Runtime v1 (Launchd + Tmux)

This runbook provides print-only commands and plist content for running
`mswea_factory_daemon_v1.py` as a long-lived process. It does not execute
commands on your behalf.

## Preconditions

- `FACTORY_ROOT` is set to the absolute factory root.
- `python3` is available in PATH.
- Repo root is the current working directory when you run the generators.

## Option A: launchd (recommended)

Generate a LaunchAgent plist (print-only):

```
FACTORY_ROOT="/abs/factory/root" GIT_STATION_ROOT="/abs/git/station" \
python3 scripts/tools/mswea_factory_daemon_launchagent_gen_v1.py
```

Copy the printed plist content into:
`~/Library/LaunchAgents/mswea.factory.daemon.v1.plist`

Install / uninstall (copy-paste):

```
launchctl load -w ~/Library/LaunchAgents/mswea.factory.daemon.v1.plist
launchctl unload -w ~/Library/LaunchAgents/mswea.factory.daemon.v1.plist
```

## Option B: tmux (debug / manual)

Generate tmux commands (print-only):

```
FACTORY_ROOT="/abs/factory/root" DAEMON_INTERVAL_SECONDS="900" \
python3 scripts/tools/mswea_factory_daemon_tmux_cmd_v1.py
```

Copy and run the printed `TMUX_START_CMD` and `TMUX_ATTACH_CMD` as needed.

## Logs

- Daemon logs: `<FACTORY_ROOT>/dashboards/daemon_log_v1.jsonl`
- Launchd logs: configured by launchd defaults or system log settings.

## Troubleshooting

- Permission or lock issues: ensure git station `.git` lock files are writable.
- Missing outputs: confirm `FACTORY_ROOT` path is correct and writable.
- Crash loops: run daemon manually once to see stderr output.
