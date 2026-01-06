# MSWEA vNext Blueprint and Task Map v1

## P3: Controlled Autonomy
Goal: enable unattended runs that stop cleanly on risk and provide full handoff evidence.

Deliverables:
- Runner v2 evidence executor (`mswea-runner`) with full stdout capture
- Preflight gate v1
- Blocked taxonomy and assumption registry
- Policy pack compiler v1 and closeout report

Success indicators:
- Runs finish as PASS/FAIL/BLOCKED with actionable handoff
- Evidence is centralized in runner artifacts

## P4: Entropy Control and Platformization
Goal: guard growth without manual aggregation or drift.

Deliverables:
- Guard manifest SSOT and loader
- Meta-guard uses manifest as runlist source
- Guard template generator
- Naming and directory normalization lint

Success indicators:
- New guards require manifest entry plus template generation
- Meta-guard runs do not rely on manual inclusion

## P5: Self-Evolving Engineering (Human-Approved)
Goal: mine evidence to propose governance improvements with human approval.

Deliverables:
- Failure pattern miner
- Drift detector
- Promotion proposal generator
- Human approval gate
- Evolution metrics dashboard

Success indicators:
- Human decisions are limited to approval/rejection
- Weekly prioritized governance proposals are produced

## Task Map (Top-Down)

### P3-000: Spec-Only (Freeze vNext Standards)
- MSWEA-P3-STD-001: `docs/mswea/standards/mswea_vnext_system_standard_v1.md`
- MSWEA-P3-CON-001: `docs/mswea/contracts/runner_evidence_executor_ssot_v2.md`
- MSWEA-P3-CON-002: `docs/mswea/contracts/runner_preflight_contract_v1.md`
- MSWEA-P3-CON-003: `docs/mswea/contracts/blocked_taxonomy_v1.md`
- MSWEA-P3-CON-004: `docs/mswea/contracts/assumption_registry_ssot_v1.md`
- MSWEA-P3-CON-005: `docs/mswea/contracts/policy_pack_schema_v1.md`
- MSWEA-P3-CON-006: `docs/mswea/contracts/guard_manifest_schema_v1.md`
- MSWEA-P3-CON-007: `docs/mswea/contracts/guard_manifest_v1.json`
- MSWEA-P3-OPS-001: `docs/mswea/ops/autonomous_runbook_v1.md`
- MSWEA-P3-STD-002: `docs/mswea/standards/mswea_vnext_blueprint_taskmap_v1.md`

### P3-100: Implementation (Runner v2 and Preflight)
- MSWEA-P3-IMPL-001: runner evidence executor v2 (`mswea-runner`)
- MSWEA-P3-IMPL-002: runner preflight v1 (gate before execution)
- MSWEA-P3-IMPL-003: evidence capture v2 (stdout + metadata)

### P3-200: Implementation (Policy Pack and Closeout)
- MSWEA-P3-IMPL-010: policy pack compiler v1
- MSWEA-P3-IMPL-011: closeout report v1

### P4-000: Spec-Only (Platformization)
- MSWEA-P4-CON-001: guard manifest schema v1
- MSWEA-P4-STD-001: guard naming and directory standard v1

### P4-100: Implementation (Manifest and Templates)
- MSWEA-P4-IMPL-001: guard manifest generator/validator
- MSWEA-P4-IMPL-002: meta-guard loader v1
- MSWEA-P4-IMPL-003: guard template generator v1

### P5-000: Spec-Only (Evolution)
- MSWEA-P5-CON-001: policy promotion rules v1
- MSWEA-P5-CON-002: evolution metrics v1

### P5-100: Implementation (Mining and Approval)
- MSWEA-P5-IMPL-001: failure pattern miner v1
- MSWEA-P5-IMPL-002: drift detector v1
- MSWEA-P5-IMPL-003: promotion proposal generator v1
- MSWEA-P5-IMPL-004: approval gate v1
