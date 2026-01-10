# Change: MSWEA Factory v1.1 (LaunchAgent generator + dashboard v2)

## Intent
Add MSWEA Factory v1.1 capabilities:
- Print-only LaunchAgent scheduler generator for factory healthchecks and optional weekly reports.
- Factory dashboard v2 aggregation (ready/blocked summary + per-project drilldown).

## Non-Goals
- No automatic install to `~/Library/LaunchAgents`.
- No sudo usage.
- No remote GitHub dependencies.

## Risks
- launchd complexity and user confusion if commands are executed manually.
- Environment injection leading to non-deterministic outputs.
- Deterministic key-line outputs must be preserved for guard usage.

## Rollout
- Staged: implement FACTORY-005, then FACTORY-006.
- Both guarded with script-only evidence.
- Validate via OpenSpec before implementation.
