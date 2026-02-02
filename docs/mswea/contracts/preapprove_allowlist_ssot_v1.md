# Command-level Pre-Approve Allowlist SSOT v1
> This SSOT defines command-level pre-approval for Codex auto-execution.
> Any action not explicitly allowed here MUST require human approval.
> Enforced by w2_preapprove_allowlist_v1_run_all.sh (fail-closed).

Policy is fail-closed: any command or path not explicitly allowed is denied.

## Allowed write paths (ONLY)
- docs/mswea/contracts/**
- scripts/guards/**
- scripts/tools/**
- backend/tests/**
- artifacts/**
- data/codex_jobs/**

## Forbidden paths (MUST)
- ~/.config/**
- ~/mswea_runner_surface/**
- /tmp/close-loop-runner/**
- **/.ssh/**
- **/Library/LaunchAgents/**
- Any path containing token, bearer, authorization

## Allowed command patterns (command-level allowlist)
- cat <<'EOF' > <allowed_path>
- cat > <allowed_path>
- chmod +x <allowed_path>
- bash scripts/guards/*.sh
- python3 scripts/tools/*.py ...
- git add <allowed_path>
- git commit -m "<message>"
- git diff
- git rev-parse --show-toplevel
- git status --porcelain
- git worktree add ...
- git worktree remove ...
- git worktree prune

### Wave2 Dry-run allowances
- codex exec --dry-run ...
- bash scripts/dev/wave2_gates.sh g0
- bash scripts/dev/wave2_gates.sh g1
- bash scripts/dev/wave2_gates.sh g2
- bash scripts/dev/wave2_gates.sh g3
- bash scripts/dev/wave2_gates.sh all

## Explicitly forbidden commands
- rm -rf
- curl / wget
- ssh / scp
- sudo
- any codex invocation that is not dry-run (deny `codex` unless it contains `exec --dry-run`)
