# NS Automation Hardening Gate v1

- governed_lane_status: `ALLOW`
- automation_mode: `CONTROLLED_GOVERNED_LANE`
- unattended automation: `BLOCKED`
- cutover_ready: `False`

## Single Entrypoint
- entrypoint_path: `/Users/dylanyeh/mswea_runner_surface/plane_tools/auto_exec_entrypoint_v1.sh`
- entrypoint_exists: `True`
- launchagent_plist_exists: `True`
- runbook_has_single_entrypoint: `True`
- runbook_has_evidence_triplet: `True`

## Blockers
- none

## Next Actions
- stay_single_entrypoint_only
- keep_one_execution_lane_plus_optional_review_and_test_lanes
- remain_governed_mode_until_stability_cutover_gate_passes

## Forbidden
- unattended_automation
- multi_task_unattended_execution
- parallel_task_executors_on_same_queue
- generator_admission_into_real_queue
