# Change: Factory v2.6 seal worker + result feedback

## Why
Factory needs a deterministic, system-controlled sealing path that consumes ready.json inputs, executes patch + guard flows, and reports results without Codex intervention.

## What Changes
- Add SSOT-backed requirements for seal worker execution and result feedback.
- Require ready.json input to follow FACTORY-048a contract.
- Require doctor fix, patch delivery policy validation, and conflict packet fallback.

## Impact
- Affected specs: mswea-factory
- Affected code: seal worker tools, feedback tooling, and dashboards
