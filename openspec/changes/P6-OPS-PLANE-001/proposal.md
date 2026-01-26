# Proposal: Plane Batch Intake (P6-OPS-PLANE-001)

## Capability Name
Plane Batch Intake (P6-OPS-PLANE-001)

## Authoritative Scope
- Batch writes to Plane are authorized only via MAC_B_PLANE.
- MAC_A_FACTORY must not write directly to Plane.
- Plane changes must be produced from Repo state, not ad hoc inputs.

## Hard Invariants
- SSOT=Repo; Repo state remains authoritative for all Plane projections.
- Plane=Projection; Plane is a derived view, not the source of truth.
- Factory Guard required for any Plane batch intake execution.
- Idempotency and drift evidence are mandatory for every batch intake.

## Phase Binding
- Allowed only in P6+ governance.
- P5 and earlier phases are explicitly forbidden.
