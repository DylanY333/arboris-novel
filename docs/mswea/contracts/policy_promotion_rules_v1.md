# Policy Promotion Rules v1

## Purpose
Define safe, controlled policy promotion for MSWEA evolution.

## Workflow
- promotion flow: proposal -> approve -> enact
- No automatic enactment. The system may generate proposals only.
- Human approval is REQUIRED to enact any policy change.

## Inputs (MUST)
- Policy packs conforming to `docs/mswea/contracts/policy_pack_schema_v1.md`
- Failure pattern summaries (future P5 miners)

## Outputs (MUST)
- Promotion proposal artifact (markdown + optional json index)
- `requires_human_approval: true`

## Approval Workflow (MUST)
- Single explicit approval action (APPROVE token or signed-off file)
- audit trail fields: who, when, commit

## Enact Rules (MUST)
- Enactment can only modify docs/mswea/** policy/standards/contracts paths.
- Enforcement changes MUST be accompanied by a guard update.

## Safety Brakes (MUST)
- If `BLOCKED_BY_ASSUMPTION_BREAK`, promotion MUST halt.
- If scope would expand, promotion MUST halt and request human decision.

## Minimal Proposal Schema
- proposal_id
- source_policy_pack_refs
- suggested_change_paths
- risk_level
- approval_status
