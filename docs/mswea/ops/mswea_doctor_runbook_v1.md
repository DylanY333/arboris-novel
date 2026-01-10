# MSWEA Doctor v1 Runbook

## What the doctor checks
- VS Code settings cleanliness for shell integration and Python terminal injection.
- Runtime shell injection indicators (TERM_PROGRAM, VSCODE_* env vars).
- Git write lock health in the current repo (.git/index.lock, .git/ORIG_HEAD.lock).
- Git Station health (root exists, .git exists, lock writable).

## Key lines and interpretation
- VSCODE_SETTINGS_WORKSPACE=PASS|FAIL|SKIP
- VSCODE_SETTINGS_USER=PASS|FAIL|SKIP
- SHELL_INJECTED=0|1
- GIT_WRITE_LOCK_OK=0|1
- GIT_STATION_ROOT=<abs>
- GIT_STATION_OK=0|1
- MSWEA_DOCTOR_OVERALL=PASS|FAIL

## VS Code settings snippet (clean)
```json
{
  "terminal.integrated.shellIntegration.enabled": false,
  "terminal.integrated.shellIntegration.decorationsEnabled": "none",
  "terminal.integrated.shellIntegration.environmentReporting": false,
  "terminal.integrated.suggest.enabled": false,
  "terminal.integrated.stickyScroll.enabled": false,
  "python.terminal.shellIntegration.enabled": false,
  "python.terminal.activateEnvironment": false,
  "python.terminal.useEnvFile": false,
  "python-envs.terminal.showActivateButton": false
}
```

## Fix steps for git lock issues
- Run `scripts/tools/mswea_git_write_fix_pack_v1.sh`.
- Re-run the doctor after applying the fix pack.

## Reminder
- Use Terminal.app or iTerm for batch git operations to avoid VS Code shell injection.
