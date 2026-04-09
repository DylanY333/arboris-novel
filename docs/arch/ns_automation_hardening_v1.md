# NS Automation Hardening v1

## Purpose
- Prove the control plane may continue in a controlled governed lane after the hardening, Resume, Sync, and Generator alignment patches.
- Keep unattended automation explicitly blocked.
- Reuse the existing single entrypoint, preflight, and stability reports instead of inventing a second automation control loop.

## Hard Rules
- Governed execution remains single-entry only:
  - `/Users/dylanyeh/mswea_runner_surface/plane_tools/auto_exec_entrypoint_v1.sh`
- Allowed parallel pattern:
  - 1 execution lane
  - up to 2 review/test/report lanes
- Unattended automation stays blocked in v1 even if governed preflight is green.
- Cutover readiness and unattended automation are not the same thing.
  - `preflight_pass=true` may still allow controlled governed execution.
  - `cutover_gate=FAIL` still blocks unattended automation and cutover claims.

## Gate Inputs
- `docs/ssot/ns_automation_hardening_preflight_snapshot_v1.json`
- `docs/ssot/ns_automation_hardening_stability_snapshot_v1.json`
- `docs/runbooks/maca_autoflow_ops_v1.md`
- the actual entrypoint script path
- the launchd plist path

The repo-local snapshots are the main-repo portable copy of the current governed lane truth. They let macA product-repo verification run without reading `plane_import` directly.

## Output Contract
- `governed_lane_status`: `ALLOW|BLOCKED`
- `automation_mode`: `CONTROLLED_GOVERNED_LANE|HOLD`
- `cutover_ready`: boolean
- `unattended_automation_allowed`: always `false` in v1
- `single_entrypoint`: entrypoint/plist/runbook checks
- `parallel_execution_policy`: `execution_lanes_allowed=1`, `review_lanes_allowed=2`
- `blockers`
- `next_actions`

## Non-Goals
- No unattended multi-task automation.
- No daemon or scheduler changes.
- No alternate execution loop.
- No automatic queue admission from generated drafts.
