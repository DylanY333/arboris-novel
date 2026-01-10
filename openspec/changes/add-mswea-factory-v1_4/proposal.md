# Change: MSWEA Factory v1.4 (Daemon LaunchAgent + Inbox Actions)

## Intent
Run the factory daemon on a schedule safely (print-only generator) and make decision inbox outputs
actionable with copy-paste templates.

## Non-Goals
- No auto-install of LaunchAgents.
- No sudo usage.
- No remote GitHub dependency.
- No silent background APPLY.

## Risk Controls
- Print-only default for generated commands.
- Apply window gate remains required for any git write.
