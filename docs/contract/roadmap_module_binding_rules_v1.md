# Roadmap ↔ Module Binding Rules v1 (SSOT, READ-ONLY)

## Binding Rules (MUST)
- Every TaskID MUST bind to exactly one Module.
- Tasks without a Module binding are invalid.

## Cross-Module Constraints (MUST)
- A Task MUST NOT modify multiple Modules unless explicitly labeled as Governance.
- Module Maps are the authoritative reconciliation layer for Task ↔ Module bindings.

## Prohibitions (MUST NOT)
- No Task may exist outside Module Maps reconciliation.
