# Change: MSWEA Factory v1.5/v2 (Decision Router + Multi-Station Federation)

## Intent
Recommend next actions without executing them and safely federate multiple stations under one factory.

## Non-Goals
- No automatic APPLY.
- No sudo usage.
- No remote GitHub dependency.
- No hidden background writes.

## Risk Controls
- Router remains suggest-only.
- Per-station single-writer rule remains.
- Apply window gate unchanged.
