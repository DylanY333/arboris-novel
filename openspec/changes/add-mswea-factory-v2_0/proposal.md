# Change: MSWEA Factory v2.0 (Station Pool Scheduler + Template Packs)

## Intent
Enable safe multi-station scheduling and portable template packs for onboarding.

## Non-Goals
- No auto-APPLY.
- No sudo usage.
- No remote GitHub dependency.

## Risk Controls
- Station-level single-writer remains enforced.
- DRY_RUN default for planners.
- Deterministic outputs for guards and audits.
