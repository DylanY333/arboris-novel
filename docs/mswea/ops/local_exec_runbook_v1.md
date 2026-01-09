# Local Exec Runbook v1

## Manual Run (DRY-RUN)
- `python3 scripts/tools/mswea_local_exec_v1.py`

## Enable APPLY Mode
- `MSWEA_LOCAL_EXEC_APPLY=1 python3 scripts/tools/mswea_local_exec_v1.py`

## BLOCKED_BY_GIT_WRITE
- Run `scripts/tools/mswea_git_write_fix_pack_v1.sh`

## Scheduling (print-only)
- `python3 scripts/tools/mswea_local_exec_install_launchagent_v1.py`
- Copy the printed `launchctl` commands if desired.

## Disable Scheduling
- `python3 scripts/tools/mswea_local_exec_uninstall_launchagent_v1.py`
- Use printed `launchctl` unload command.
