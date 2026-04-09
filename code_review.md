# Novel System Code Review

Use this document as the repo-scoped review rubric for work in the canonical Novel System repo.
It informs review quality only and does not define execution truth or promotion truth.

## Review Buckets

- Contract / SSOT alignment: changes must preserve declared interfaces, state contracts, and canonical-root assumptions.
- Runtime and guard compatibility: changes must not bypass governed entrypoints, canonical host routing, or safety guards.
- Scope isolation: diffs should stay minimal and avoid unrelated cleanup in governance-sensitive areas.
- Evidence and machine-readable outputs: changes that touch governed lanes should preserve deterministic artifacts and verifier compatibility.
- Test and regression expectations: changed behavior needs targeted proof, not prose-only claims.
- Anti-patterns: silent fallback, ambiguous authority, mirror-targeted mutation, and large speculative rewrites are not acceptable.

## Governance Consumers

- `AUTO-MACB-NS-AUDIT-EXPORT-PIPELINE-001`
- `AUTO-MACB-NS-SELF-HEAL-PROPOSAL-001`
- This document informs review quality only.
- It does not define execution truth or promotion truth.
