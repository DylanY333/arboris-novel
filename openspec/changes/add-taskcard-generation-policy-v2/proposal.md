# Change: TaskCard Generation Policy v2 Bootstrap + PM Backlog Block

## Why
The repo currently lacks a TaskCard Generation Policy v2 SSOT+guard+test, blocking any v2.1 upgrade. We need a minimal bootstrap proposal that defines scope and dependencies without implementing runtime behavior.

## Scope
- Add `docs/mswea/contracts/taskcard_renderer_generation_policy_v2.md` (SSOT for generation policy v2)
- Add `scripts/guards/mswea_taskcard_generation_policy_v2_run_all.sh` (guard for token enforcement)
- Add `tools/mswea/tests/test_taskcard_generation_policy_v2.py` (minimal policy rendering test)
- Add `docs/mswea/research/P0-RENDER-002.github_search.md` (research references for block injection patterns)

## Dependencies
- `AGENTS.md` OpenSpec proposal requirement (must precede implementation)
- `docs/mswea/contracts/taskcard_renderer_ssot_v1.md`
- `docs/mswea/contracts/codex_taskcard_header_ssot_v1.md`
- `docs/mswea/contracts/codex_taskcard_execution_ssot_v1.md`
- TaskMap reconciliation gate tag: `mswea-factory-v2.7-taskmap-reconciliation-gate-v1`
- Gate path: `./scripts/guards/mswea_taskmap_reconciliation_v1_run_all.sh`
- Evidence path: `docs/mswea/evidence/taskmap_reconciliation_v1.json`

## Acceptance
- `./scripts/guards/mswea_factory_preflight_gate_v1_run_all.sh` passes
- `./scripts/guards/mswea_taskcard_generation_policy_v2_run_all.sh` passes
- `python3 -m pytest -q -o addopts= tools/mswea/tests/test_taskcard_generation_policy_v2.py` passes

## Non-goals
- Do not modify existing SSOTs (append-only references are a separate task)
- Do not change TaskMap reconciliation gate implementation
- Do not modify `.gitignore`

## Governance
- Proposal required by `openspec/AGENTS.md`
- Implementation must follow `openspec/AGENTS.md` Stage 2 after this proposal exists
