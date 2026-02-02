# Rationale: Plane Batch Intake (P6-OPS-PLANE-001)

## Why it cannot be directly scripted
- Direct scripts bypass governance gates and can mutate Plane without auditability.
- Scripting alone cannot guarantee idempotency, drift detection, or provenance.

## Why OpenSpec + Mechanization Registry + Close-loop Evidence are required
- OpenSpec defines the capability contract and prevents silent scope expansion.
- Mechanization Registry provides the authoritative execution path and ownership.
- Close-loop evidence proves execution matches spec and drift is contained.

## Non-Goals
- Real-time bi-directional sync is not in scope.
- Plane-to-Repo write-back is not allowed.
