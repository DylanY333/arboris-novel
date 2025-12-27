# Multi-Chat Protocol v2 (SSOT, READ-ONLY)

## Roles & Responsibilities (MUST)
- Architect: Defines TaskCard scope, constraints, and SSOT references.
- Builder: Implements ONLY within TaskCard scope and provides evidence.
- Reviewer: Validates against SSOT and evidence; Rejects must include router output.
- PM: Summarizes and applies only when Closed criteria are met.

## Lifecycle (MUST)
TaskCard → Builder Output → Review → PM Summary → (optional) pm_apply

## Evidence Rules (MUST)
- Evidence MUST be script-only stdout / evidence_reply_pack.
- Reject MUST include router stdout per `docs/contract/reviewer_reject_router_requirement_v1.md`.

## Fallback Rules (MUST)
- Fallback routing MUST follow `docs/contract/reject_fallback_routing_rules_v1.md`.

## Closed Criteria (MUST)
- Closed criteria MUST follow `docs/contract/task_closed_criteria_v1.md`.

## P0 Rules (MUST)
- P0 autotest and tag=HEAD rules MUST follow:
  - `docs/contract/task_to_ci_mapping_v1.md`
  - `docs/contract/tag_head_policy_v1.md`

## pm_apply Rules (MUST)
- pm_apply MUST follow `docs/contract/pm_apply_suggestions_v2.md`.

## System Soul Consistency (MUST)
- Axes and consistency rules MUST follow:
  - `docs/contract/system_soul_axes_v1.md`
  - `docs/contract/roadmap_module_binding_rules_v1.md`
  - `docs/contract/spec_consistency_rules_v1.md`

## Non-Bypass Clauses (MUST)
- Builder MUST NOT author or modify Specs.
- Reviewer MUST NOT accept non-stdout evidence.
- PM MUST NOT mark Done or apply before Closed criteria are satisfied.

## Guard Template Policy (MUST)
- Guard policy references MUST follow:
  - `docs/contract/guard_template_requirements_v1.md`
  - `docs/contract/guard_cache_ignore_policy_v1.md`
