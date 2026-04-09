# Control Plane Execution Order v1

CURRENT_FAMILY=NS-OPS-AUTOMATION-HARDENING-001

UNLOCK_CONDITION=
- Resume alignment patch sealed
- Plane Sync alignment patch sealed
- Skill-to-TaskCard alignment patch sealed
- automation hardening gate report exists
- governed lane remains single-entry only
- unattended automation remains blocked

FORBIDDEN_BEFORE_UNLOCK=
- any new control-plane family
- generator admission into the real queue
- unattended automation
- alternate execution loop
- multi-task unattended execution
- parallel task executors on the same queue

NEXT_LEGAL_STAGE=governed_mode_only
NEXT_LEGAL_FAMILY=NONE
WHY_NEXT=Automation hardening is the terminal control-plane family for this sequence; after it lands, the system must remain in controlled governed mode until a separate explicit cutover or unattended-automation plan is approved.

## Locked Follow-on Order
1. Complete `NS-OPS-AUTOMATION-HARDENING-001`.
2. Produce `ns_automation_hardening_gate_report_v1`.
3. Stay in controlled governed mode.
4. Do not open another control-plane family without a new explicit plan.

## Governance Notes
- `ns_automation_hardening_gate_report_v1` is a governance artifact, not a new family.
- No direct jump to unattended automation is allowed from this hardening track.
- The absence of an execution-order artifact is treated as loss of mainline control.
