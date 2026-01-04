# Novel System Adapter Spec v1

## adapter_id (MUST)
- adapter_id = "novel_system"

## repo_root_discovery (MUST)
Locate Novel System repo root by presence of:
- openspec/
- scripts/guards/

## Supported Capabilities (MUST)
- scope_guard_command(job)
- evidence_pack_command(job)
- verify_command(job)

## Evidence Semantics (MUST)
- PASS iff guard exit code == 0
- FAIL iff guard exit code != 0
- stdout MUST be preserved verbatim

## permissions_allowlist (MUST)
Commands limited to bash/python/git (read-only except worktree).

## Artifacts Mapping (MUST)
Map Novel System guard outputs into MSWEA Evidence Pack 4-piece set:
- changes.cached.patch
- evidence.stdout
- status.json
- handoff.json

## Non-Goals (MUST NOT)
- adapter MUST NOT modify openspec/**
- adapter MUST NOT bypass Novel System governance guards
