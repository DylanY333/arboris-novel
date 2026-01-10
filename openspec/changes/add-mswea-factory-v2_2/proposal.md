# Change: Factory v2.2 (Bootstrap Wizard + Federated Apply Window)

## Intent
Enable easier onboarding via a bootstrap wizard and safer writes via station-level apply window gating.

## Non-goals
- No auto-sudo or elevated privileges
- No remote GitHub dependency
- No hidden APPLY or background writes
- No changes to VSCode settings

## Risks
- Wizard could hide critical inputs; require explicit prompts/flags
- Station-level gating adds complexity to allowlist management
- Deterministic output requirements must be preserved across tools

## Rollout
- Staged delivery: MSWEA-FACTORY-017 then MSWEA-FACTORY-018
- Guarded with script-only evidence per task
- DRY_RUN defaults and explicit allowlist requirements
