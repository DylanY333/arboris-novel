# Change: add-ns-ux-213-215-governance

## Why
P4 Advice governance requires explicit enablement, scope constraints, and exhaust rules to prevent P3 regressions.

## What Changes
- Add NS-UX-213 Advice Enable Switch (explicit consent gate)
- Add NS-UX-214 Advice Scope Contract (scope limits)
- Add NS-UX-215 Advice Exhaust & Cooldown (usage limit)

## Impact
- Affected specs: ux (new governance deltas)
- Affected code: guards/validators/meta guard wiring (future implementation)
