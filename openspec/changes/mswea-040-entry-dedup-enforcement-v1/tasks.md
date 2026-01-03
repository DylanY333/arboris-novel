# Tasks — mswea-040-entry-dedup-enforcement-v1

## This change is spec-only.
No runtime or script changes are allowed in this change proposal.

## Post-Approval Implementation TaskCards (to be created separately)
- MSWEA-040-Impl-v1: Implement canonical_key computation and entry enforcement hook.
- MSWEA-040-Guard-v1: Add mswea_040_dedup_entry_v1_run_all.sh proving ACCEPT then REJECT_DUP.
- MSWEA-040-Cleanup-v1 (optional): Remove redundant downstream de-dup behaviors once entry enforcement is stable.

## Acceptance Criteria for this change
- spec.md exists and defines canonical_key, normalization rules, index schema, and enforcement semantics.
- proposal.md and tasks.md present.
- openspec validate mswea-040-entry-dedup-enforcement-v1 --strict passes.

## Checklist
- [x] Proposal file created
- [x] Spec delta created under `specs/workflow/spec.md`
- [x] Tasks file updated
- [x] Validation passes (`openspec validate mswea-040-entry-dedup-enforcement-v1 --strict`)
