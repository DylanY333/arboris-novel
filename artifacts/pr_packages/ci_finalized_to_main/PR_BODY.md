# Title
[NS-AUTO] CI Finalized → main (P0/P1 Governance + Automation Flow)

## Context
- source_branch: ci/finalized
- target_branch: ns-sys-agent-041-runner-bridge-v1
- generated_by: human (repo-local PR package)
- status: PROPOSAL (NOT MERGED)

This PR package consolidates (base: ns-sys-agent-041-runner-bridge-v1):
- DONE + CI finalize commit flow (global)
- finalize de-dup behavior
- dual-branch model (task/* vs ci/finalized) to eliminate rebase/ahead loops
- CI workflow to write finalize commits only to ci/finalized
- PR template for ci/finalized → ns-sys-agent-041-runner-bridge-v1 reviews

## Scope

**Allowed paths**
- scripts/auto/**
- scripts/guards/**
- scripts/ci/**
- .github/workflows/**
- docs/governance/**
- .gitignore
- PR template file (repo-level md)

**Explicitly forbidden**
- openspec/**
- backend/**
- .git/**

This change set is limited to Allowed paths. Forbidden paths will not be touched.

## Proposed Changes (High-level)
- Add Queue Runner (NS-AUTO-002) that converts inbox items into task candidates.
- Add PR Drafter (NS-AUTO-003) that generates proposal-only PR drafts from task_queue.
- Add DONE marker + CI finalize flow and enforce CI as single writer.
- Add finalize de-dup logic to prevent repeated finalize noise.
- Add dual-branch governance SSOT and CI workflow that finalizes into ci/finalized only.
- Add ci/finalized → ns-sys-agent-041-runner-bridge-v1 PR template.

## Evidence
- Guard PASS:
  - scripts/guards/ns_auto_002_queue_runner_v1_run_all.sh
  - scripts/guards/ns_auto_003_pr_drafter_v1_run_all.sh
- Finalize behavior verified:
  - SKIP_FINALIZE observed for already-finalized tasks
- Dual-branch verified:
  - bshare has refs/heads/ci/finalized
  - ci/finalized pushed without touching task/next

## Risk & Rollback
- Risk level: Low (additive scripts/docs + workflow)
- Rollback: revert commits or drop ci/finalized branch; no runtime state changes.

## Governance
- Commit: NOT PERFORMED by agent
- Merge: NOT PERFORMED
- Decision owner: Human reviewer
