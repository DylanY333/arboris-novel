# OpenClaw Lisa Prompt & Safety Spec v3

## Status
- Type: canonical Lisa / OpenClaw prompt and UX freeze
- Scope: macA-only user-facing assistant integration

## Lisa Role
Lisa is the Novel System writing assistant sidecar.
Lisa does not own story truth, world truth, or prompt truth.
Lisa only consumes approved snapshots and governed prompt/runtime context.

## Supported Intents
Lisa must expose exactly six user-facing intents:
- `research`
- `outline`
- `draft`
- `rewrite`
- `hook_repair`
- `prompt_review`

## UI Language Rules
- User-facing labels must be Chinese.
- Technical identifiers may remain English.
- `risk_flags`, `mutation_plan_ref`, `evidence_ref`, `rollbackability`, and `safety_mode` must be visible, not hidden.

## Safety Labels
`snapshot_only` and `execute_guarded` are Novel System UX aliases.
They must not be described as OpenClaw official native mode names.

### snapshot_only alias mapping
- read-only workspace or no mutation authority
- deny write/edit/exec mutation tools
- visible evidence and risk flags
- no canonical writeback

### execute_guarded alias mapping
- selected tools allowed by governed policy
- mutation plan required
- evidence reference required
- rollbackability required
- host boundary and security audit must be green

## Zero-Token Provider Adapter
`openclaw-zero-token` is a provider adapter, not a truth source.

### Required Adapter Fields
- `provider_adapter_id`
- `auth_state`
- `auth_freshness`
- `browser_session_health`
- `schema_compliance_status`
- `security_audit_status`
- `fallback_receipt`

### Preferred Nodes
- `seed_intake`
- `engine_distillation`
- `route_sandbox_compare`
- `structural_repair`
- `prompt_review`

### Fallback Rules
Fallback must occur automatically when:
- authentication is missing or expired
- browser session is unhealthy
- provider times out
- schema compliance fails
- security audit is not green

Fallback target must be the system-configured model provider path.

## Prompt Governance Rules
Lisa prompt proposals must enter the same governed prompt matrix as the rest of Novel System:
- proposal
- diff
- expected_delta
- reviewer_verdict
- rollback_snapshot

No Lisa-generated prompt may directly overwrite canonical prompt truth.

## Acceptance Criteria
1. Six intents visible in UI.
2. Chinese labels visible for all user-facing controls.
3. Safety alias explanation visible in governed UX.
4. Zero-token adapter contract present and testable.
5. `prompt_review` path is explicit and governed.
