# MSWEA Core Code Root SSOT v1

## Purpose
Freeze Phase 1+ code placement and prevent path drift.

## Roots (MUST)
- mswea_core_root: tools/mswea/mswea_core
- tests_root: tools/mswea/tests
- adapters_root: tools/mswea/mswea_core/adapters
- artifacts_root: artifacts/mswea/tasks

## Rules (MUST)
- Phase 1+ code MUST live under tools/mswea; do not modify mini-swe-agent unless explicitly scoped.
- No Schema Drift: adding new roots requires a new contract TaskCard.
- Guard naming: scripts/guards/mswea_p1_<task>_v1_run_all.sh
