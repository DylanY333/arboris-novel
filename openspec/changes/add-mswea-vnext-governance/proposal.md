# Change: MSWEA vNext governance and execution standards

## Why
MSWEA needs a clear, enforceable standard for autonomous execution, evidence capture, and escalation. Without a single source of truth, autonomy increases risk and guard sprawl.

## What Changes
- Add MSWEA vNext governance capability covering runner evidence execution, preflight gating, and deterministic evidence rules.
- Define blocked taxonomy and assumption registry rules to enforce human decision gates.
- Require a machine-readable guard manifest and policy promotion workflow for controlled evolution.
- Define standard document set and paths under `docs/mswea/` to serve as SSOT and operational runbooks.

## Impact
- Affected specs: `specs/mswea-governance/spec.md` (new capability)
- Affected docs: new MSWEA standards/contracts/runbooks under `docs/mswea/`
- Affected tooling: future runner/preflight/guard-manifest tooling (implementation phase)
