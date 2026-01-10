# OpenSpec Proposal: MSWEA Factory v2.3 Agent/Execution Decoupling

## Change ID
add-mswea-factory-v2_3-decoupling

## Intent
Establish strict, system-level decoupling between Agent output and execution so Agents only produce descriptors/packets and Factory/Local Exec is the only executor.

## Non-goals
- No auto-sudo or elevated privileges
- No remote GitHub dependency
- No hidden APPLY or background writes
- No changes to VSCode settings

## Risks
- Boundary violations may occur without explicit linting; require policy-level blocking
- Additional contracts increase validation overhead; keep outputs deterministic

## Rollout
- Spec-only proposal covering FACTORY-019 through FACTORY-025
- No implementation in this batch
- Future implementation gated by approval of this proposal
