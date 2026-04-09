## ADDED Requirements
### Requirement: Lisa-Six-Intent-Chinese-First
Lisa SHALL expose six governed intents to the user-facing Novel System surface: `research`, `outline`, `draft`, `rewrite`, `hook_repair`, and `prompt_review`, and the panel SHALL present them in Chinese-first UI wording.

#### Scenario: User sees six governed intents
- **WHEN** a user opens the Lisa sidecar in WritingDesk
- **THEN** the panel SHALL show the six canonical intents with Chinese labels rather than hiding them behind generic English-only action groups

### Requirement: Lisa-Displays-Governance-State
Lisa SHALL visibly display `risk_flags`, `mutation_plan_ref`, `evidence_ref`, `rollbackability`, and `safety_mode` for governed interactions.

#### Scenario: Prompt review shows risk and rollback state
- **WHEN** Lisa returns a prompt review proposal
- **THEN** the panel SHALL show the associated risk flags, mutation plan, evidence reference, rollback readiness, and current safety mode before any writeback path is offered

### Requirement: Safety-Modes-Are-Product-Aliases
`snapshot_only` and `execute_guarded` SHALL be treated as Novel System UX aliases and SHALL NOT be represented as native OpenClaw mode names.

#### Scenario: Alias mode maps to OpenClaw controls
- **WHEN** the UI shows `snapshot_only` or `execute_guarded`
- **THEN** the implementation SHALL map those labels to OpenClaw-compatible controls such as read-only workspace access, tool allow/deny, audit state, and guarded mutation rather than claiming they are official OpenClaw built-ins

### Requirement: Zero-Token-Is-A-Provider-Adapter
`openclaw-zero-token` SHALL be treated as a provider adapter for selected high-value model steps and SHALL expose `provider_adapter_id`, `auth_state`, `auth_freshness`, `browser_session_health`, `schema_compliance_status`, `security_audit_status`, and `fallback_receipt`.

#### Scenario: Zero-token failure falls back without truth drift
- **WHEN** zero-token auth, browser health, schema compliance, or security audit fails
- **THEN** the system SHALL automatically fall back to the existing configured model provider while preserving the same schema, governance, and evaluation requirements

### Requirement: Prompt-Governance-Uses-Overlay-Families
Prompt governance for Lisa SHALL support base family prompts plus `engine`, `repair`, and `safety` overlays, all of which MUST move through proposal, diff, expected_delta, reviewer_verdict, and rollback_snapshot.

#### Scenario: Overlay cannot silently overwrite canonical prompt
- **WHEN** Lisa proposes an engine-specific or safety-specific prompt change
- **THEN** the system SHALL require explicit reviewer verdict and rollback-ready state before canonical prompt mutation is allowed
