# Command-level Pre-Approve Allowlist SSOT v1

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

## Explicitly forbidden commands
- rm -rf
- curl / wget
- ssh / scp
- sudo
