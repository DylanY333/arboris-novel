# Novel System Tech Debt Tracker

This tracker is for backlog context in the canonical Novel System repo.
It is not runtime authority, payload authority, or promotion authority.

## Debt Taxonomy

- product_debt
- governance_debt
- harness_debt
- docs_debt

## Status Fields

- severity: low | medium | high
- status: open | planned | in_progress | blocked | closed
- owner
- dependencies
- next_action

## Exclusion Note

Governance evidence, review-stage packets, validation bundles, and retained seal/review artifacts are excluded from ordinary debt buckets.
They are not stale docs debt by default.

## Governance Alignment

- `AUTO-MACB-NS-RECERT-BATCH-001`
- `AUTO-MACB-NS-REPEAT-ERROR-LEDGER-001`
- `AUTO-MACB-NS-LANDING-RETENTION-RECORD-001`
- `AUTO-MACB-NS-POST-SEAL-CHECK-001`
- Governance evidence and review-stage artifacts are excluded from ordinary debt buckets.
- This tracker is backlog context, not runtime authority.
