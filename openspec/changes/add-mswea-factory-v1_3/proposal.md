# Change: MSWEA Factory v1.3 (Decision Inbox + Apply Window)

## Intent
Turn daemon outputs into a single human decision inbox and provide a controlled apply window for git writes.
All behavior is local-only with no GitHub dependency.

## Non-Goals
- No silent background APPLY.
- No auto-sudo.
- No modifying VSCode settings.
- No remote GitHub dependency.

## Risk Controls
- APPLY window requires explicit env gate plus project allowlist.
- Audit trail written for every apply window decision.
- Default behavior is dry-run/plan-only.
