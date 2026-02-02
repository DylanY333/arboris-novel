# Impact: Plane Batch Intake (P6-OPS-PLANE-001)

## Factory Impact
- Enables governed Plane batch intake under MAC_B_PLANE with explicit invariants.
- Adds a defined governance capability for Plane projection updates.

## Codex Impact
- Codex must refuse any Plane batch intake without an approved OpenSpec.
- Execution is limited to P6+ and must route through the registered mechanism.

## Guards Impact
- Guards can reject Plane batch actions that lack the OpenSpec or evidence.
- Guards can enforce MAC_B_PLANE-only execution and P6+ phase binding.
