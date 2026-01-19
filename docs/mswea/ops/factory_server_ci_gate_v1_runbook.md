# Factory Server/CI Gate v1 Runbook

## Purpose
- Enforce guard checks on server/CI even if local hooks are bypassed.

## CI Gate (local/CI)
- Run: `./scripts/ci/mswea_factory_ci_gate_v1.sh`
- Deterministic failure reasons:
  - `REASON=EXECBIT_TREE_INVALID` (tree-based exec-bit check failed)
  - `REASON=PRECHECK_FAIL` (preflight gate failed)
  - `REASON=RESEARCH_GATE_FAIL` (hooks research gate failed)
  - `REASON=HOOKS_SMOKE_FAIL` (hooks smoke gate failed)
- Exec-bit scope: only `scripts/guards/*.sh` (top-level guards; excludes `scripts/guards/_lib/*.sh`)

## Server Hook Install (bare repo)
- Install: `python3 scripts/tools/mswea_factory_server_hook_install_v1.py --bare-git-dir /path/to/bare.git`
- Hook behavior:
  - For each incoming ref, create a temporary checkout via `mktemp -d`
  - Run `./scripts/ci/mswea_factory_ci_gate_v1.sh` inside the checkout

## Smoke Guard
- Run: `./scripts/guards/mswea_factory_server_ci_gate_smoke_v1_run_all.sh`
- Behavior: uses `mktemp -d` for bare repo + worktree and pushes an empty commit to trigger the hook.

## Uninstall / Rollback
- Remove hook: `rm /path/to/bare.git/hooks/pre-receive`

## Common Failures
- Exec-bit failure: set exec bit in git index for guards (only task-scoped guards).
- Preflight failure: clean the workspace and satisfy the preflight gate.
- Research failure: ensure `docs/mswea/research/P0-HOOK-001.github_search.md` is tracked and valid.
- Hooks smoke failure: verify `scripts/tools/mswea_factory_hooks_install_v1.py` and templates are intact.
