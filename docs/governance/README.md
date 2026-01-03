# Governance Index

## Governance SSOT Root
- Root directory: `docs/governance/`
- All governance and process documents MUST live here; relocate strays into this folder to keep a single source of truth.

## Naming Convention
- Use `lower_snake_case.md` for all governance file names to keep stable, quotable slugs.

## Required Sections for Each Governance Doc
- Include these stable headings in every file: `Purpose`, `Rules`, `Enforcement`, `Examples`.
- Keep wording under each heading concise and enforceable.

## Evidence Gate Support
- Provide durable headings and avoid renaming them once published so verbatim excerpts remain valid.
- Write normative statements (MUST/SHALL) that can be cited without additional context.

## Terminology SSOT
- Frozen Done: Deliverable is completed and locked; changes require explicit governance approval.
- Ready: Scoped, groomed, and clear enough to start execution immediately.
- Done: Implemented and validated against acceptance criteria; may still evolve under change control.
- Backlog: Captured but not yet prioritized or ready for execution.

## Governance Index
- `docs/governance/README.md` — Canonical governance index and rules of record.
- `docs/governance/auto_failure_triage_rules_ssot_v1.md` — NS-AUTO-010 auto failure/lock/triage rules SSOT v1.
- `docs/governance/auto_done_ci_finalize_flow_ssot_v1.md` — NS-AUTO-020 DONE + CI finalize commit flow SSOT v1.
- `docs/governance/dual_branch_ci_finalize_ssot_v1.md` — NS-AUTO-P1-040 dual-branch CI finalize governance SSOT v1.
- `docs/governance/guard_scripts_executable_policy_ssot_v1.md` — NS-OPS-010 guard scripts executable policy SSOT v1.
- `docs/governance/task_routing_policy_ssot_v1.md` — Task routing policy SSOT v1 (task candidates, permissions, and governance gates).
- (Add new governance docs here following the instructions below.)

## How to Add a Governance Doc
- Place the new file under `docs/governance/` and name it with `lower_snake_case.md`.
- Include the required `Purpose`, `Rules`, `Enforcement`, and `Examples` sections with stable headings.
- Add a bullet in the Governance Index above linking to the new file with a brief description.
- Keep headings stable so Evidence Gate can reference them verbatim; add cross-links elsewhere only when necessary and without duplication.
