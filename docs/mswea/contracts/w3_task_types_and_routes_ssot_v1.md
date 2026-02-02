# W3 Task Types and Routes SSOT v1
> SSOT ID: w3_task_types_and_routes_ssot_v1

W3 task routing is fixed to the following template:

- Type: Pilot (L2B) -> L3 apply -> L3.5 tag -> L4 close-loop
- Type: Doc-only -> L2B patch-only (docs/ only) -> L3 apply -> L4 close-loop
- Type: Code change -> L2B patch-only (worktree) -> L3 apply (gates required) -> L3.5 tag -> L4 close-loop

Routing constraints:
- MAC_A performs L2B and L3.
- MAC_B performs L4 writeback and any Plane token access.
- No task bypasses L3 apply checks.
