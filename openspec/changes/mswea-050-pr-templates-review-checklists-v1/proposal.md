# OpenSpec Change Proposal
Change-ID: mswea-050-pr-templates-review-checklists-v1
Capability: system
Type: spec-only governance (no runtime change)
Status: PROPOSED

## Summary
Introduce MSWEA PR templates + review checklists v1 as a governance standard:
- Standard PR body structure aligned with existing proposal/candidate semantics.
- Standard reviewer checklist focused on scope, evidence, and branch-role governance.
- Applies to ci/finalized -> main merge batches and related MSWEA changes.

## Motivation
Review quality and governance compliance currently depend on memory and ad-hoc text.
A deterministic template + checklist reduces noise, prevents scope drift, and accelerates reviews.

## Non-Goals
- No runtime behavior changes.
- No CI workflow changes.
- No OpenSpec schema changes outside this delta.

## Deliverables
- spec.md defining required sections, evidence format, and branch semantics references.
- tasks.md listing post-approval tasks to add actual template/checklist docs and index entries.
