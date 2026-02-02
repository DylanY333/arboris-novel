# P6-MOD-AUDIT-MAC_A-v1 (MAC_A mechanization/module inventory)

## Module index (by domain)
### Factory
- Factory Guard Suite (paths: 90)
- Factory Tools Core (paths: 60)
- Factory Seal Pipeline (paths: 11)

### MSWEA Core
- Gate Scripts (paths: 17)
- MSWEA Runner (paths: 1)
- Local Exec Suite (paths: 14)
- Weekly Scheduler Suite (paths: 5)
- MSWEA Doctor/Status Tools (paths: 3)
- Task Registry/Map Utilities (paths: 3)
- Governance Contracts (paths: 41)

### GitStation
- GitStation Utilities (paths: 6)

### Tools
- NS UX Validators (paths: 79)
- NS Ops Validators (paths: 73)
- NS Eval / PE / System Guards (paths: 23)
- Plane Writeback (paths: 1)

### Novel Repo Modules
- Module Maps (Novel System) (paths: 18)

## Module details
### Factory :: Factory Guard Suite
- Purpose: Runs factory-specific guard gates for SSOT, impl, and operational checks in MAC_A workflows.
- Canonical entrypoints: bash scripts/guards/mswea_factory_001_ssot_v1_run_all.sh, bash scripts/guards/factory_101_codex_cli_receipt_v1_run_all.sh
- Inputs/Outputs: Repo root, temp workspace dirs, guard-specific CLI flags, environment variables (e.g., FACTORY_ROOT, APPLY_WINDOW). / STDOUT/STDERR log lines and exit code; some guards emit structured evidence paths.
- Writes: Temp dirs under /tmp and guard scratch folders; may write artifacts under repo artifacts/ depending on guard.
- Dependencies: bash, python3, rg, git.
- Evidence expectations: Exit code 0 with expected guard assertions; guard stdout contains PASS/READY markers when defined.
- Registry status: REGISTER (Primary MAC_A entrypoints; failure blocks factory/TaskCard flows.)
- Paths (count=90):
```text
scripts/guards/factory_098_codex_job_packet_ssot_v1_run_all.sh
scripts/guards/factory_099_taskcard_renderer_ssot_v1_run_all.sh
scripts/guards/factory_100_auto_fix_job_emitter_v1_run_all.sh
scripts/guards/factory_100_openspec_proposal_v1_run_all.sh
scripts/guards/factory_101_codex_cli_receipt_v1_run_all.sh
scripts/guards/factory_102_single_task_autoloop_v1_run_all.sh
scripts/guards/factory_seal_pipeline_entry_alias_v1_run_all.sh
scripts/guards/factory_seal_request_consumer_entry_resolver_v1_run_all.sh
scripts/guards/mswea_factory_001_ssot_v1_run_all.sh
scripts/guards/mswea_factory_002_v1_run_all.sh
scripts/guards/mswea_factory_003_v1_run_all.sh
scripts/guards/mswea_factory_004_v1_run_all.sh
scripts/guards/mswea_factory_005_v1_run_all.sh
scripts/guards/mswea_factory_006_v1_run_all.sh
scripts/guards/mswea_factory_007_v1_run_all.sh
scripts/guards/mswea_factory_008_v1_run_all.sh
scripts/guards/mswea_factory_009_v1_run_all.sh
scripts/guards/mswea_factory_010_v1_run_all.sh
scripts/guards/mswea_factory_011_v1_run_all.sh
scripts/guards/mswea_factory_012_v1_run_all.sh
... (see stdout for full list)
```

### Factory :: Factory Tools Core
- Purpose: Implements factory operations: init, registry sync, seal pipeline, metrics, dashboards, and policy enforcement.
- Canonical entrypoints: python3 scripts/tools/mswea_factory_init_v1.py --root <factory_root>, python3 scripts/tools/mswea_factory_seal_gate_orchestrator_v1.py --factory-root <factory_root>
- Inputs/Outputs: Factory root paths, repo root, CLI flags, JSON schemas, env vars. / STDOUT/STDERR, JSON payloads, readiness results.
- Writes: Factory root state, artifacts/, and generated JSON evidence where applicable.
- Dependencies: python3, json tooling, git (for repo state).
- Evidence expectations: Exit code 0 plus expected stdout keys defined by guards/contracts (e.g., READY, RESULT=PASS).
- Registry status: REGISTER (Guard-invoked mechanization tools executed locally on MAC_A.)
- Paths (count=60):
```text
scripts/tools/emit_sealed_payload_v1.sh
scripts/tools/mswea_factory_102_fixture_builder_v1.py
scripts/tools/mswea_factory_102_single_task_autoloop_v1.py
scripts/tools/mswea_factory_agent_metrics_v1.py
scripts/tools/mswea_factory_apply_window_v1.py
scripts/tools/mswea_factory_apply_window_v2.py
scripts/tools/mswea_factory_approval_packet_read_v1.py
scripts/tools/mswea_factory_approval_packet_render_v1.py
scripts/tools/mswea_factory_bootstrap_wizard_v1.py
scripts/tools/mswea_factory_codex_job_dispatch_v1.py
scripts/tools/mswea_factory_codex_receipt_writer_v1.py
scripts/tools/mswea_factory_codex_result_intake_v1.py
scripts/tools/mswea_factory_conflict_packet_v1.py
scripts/tools/mswea_factory_daemon_launchagent_gen_v1.py
scripts/tools/mswea_factory_daemon_tmux_cmd_v1.py
scripts/tools/mswea_factory_daemon_v1.py
scripts/tools/mswea_factory_dag_export_v1.py
scripts/tools/mswea_factory_dashboard_v2.py
scripts/tools/mswea_factory_decision_aging_v1.py
scripts/tools/mswea_factory_decision_inbox_actions_v1.py
... (see stdout for full list)
```

### Factory :: Factory Seal Pipeline
- Purpose: Generates and executes seal pipeline steps for factory results and gate orchestration.
- Canonical entrypoints: python3 scripts/tools/mswea_factory_seal_exec_v1.py --factory-root <factory_root>, bash scripts/guards/factory_seal_pipeline_entry_alias_v1_run_all.sh
- Inputs/Outputs: Factory root, seal request JSON, codex result payloads. / Seal receipts, readiness JSON, stdout status keys.
- Writes: Factory seal inbox/state directories and artifact outputs.
- Dependencies: python3, json tooling.
- Evidence expectations: Exit code 0 with seal pipeline stdout keys and generated receipt artifacts.
- Registry status: REGISTER (Seal pipeline is a critical mechanization entrypoint on MAC_A.)
- Paths (count=11):
```text
scripts/guards/factory_seal_pipeline_entry_alias_v1_run_all.sh
scripts/guards/factory_seal_request_consumer_entry_resolver_v1_run_all.sh
scripts/tools/mswea_factory_seal_exec_v1.py
scripts/tools/mswea_factory_seal_feedback_v1.py
scripts/tools/mswea_factory_seal_gate_orchestrator_v1.py
scripts/tools/mswea_factory_seal_inbox_v1.py
scripts/tools/mswea_factory_seal_pipeline_entry_alias_v1.py
scripts/tools/mswea_factory_seal_request_from_codex_result_v1.py
scripts/tools/mswea_factory_seal_request_schema_v1.py
scripts/tools/mswea_factory_seal_state_models_v1.py
scripts/tools/mswea_factory_seal_worker_v1.py
```

### MSWEA Core :: Gate Scripts
- Purpose: Routes and enforces gate checks and preflight policies for execution flows.
- Canonical entrypoints: bash scripts/gates/preflight_impl_v1.sh, bash scripts/gates/route_from_review_v2.sh
- Inputs/Outputs: Repo root, environment flags, guard outputs. / Exit code, stdout gate routing decisions.
- Writes: Typically none; may write temp routing files as needed.
- Dependencies: bash, rg, git.
- Evidence expectations: Exit code 0 with gate routing confirmation or explicit fail message.
- Registry status: REGISTER (Gate entrypoints are part of MAC_A guard execution flow.)
- Paths (count=17):
```text
scripts/gates/_gx_lib_v1.sh
scripts/gates/_lib_gate_v1.sh
scripts/gates/codex_preflight_marshal_v1.sh
scripts/gates/gate_tree_classify_v1.sh
scripts/gates/guard_template_v1.sh
scripts/gates/gx_01_git_fs_lock_v1.sh
scripts/gates/gx_02_shell_mismatch_v1.sh
scripts/gates/gx_03_tooling_missing_v1.sh
scripts/gates/gx_04_repo_policy_drift_v1.sh
scripts/gates/gx_05_pytest_pollution_v1.sh
scripts/gates/gx_detect_v1.sh
scripts/gates/preflight_impl_v1.sh
scripts/gates/preflight_release_freeze_v1.sh
scripts/gates/preflight_spec_only_v1.sh
scripts/gates/route_from_review_v1.sh
scripts/gates/route_from_review_v2.sh
scripts/gates/route_on_failure_v1.sh
```

### MSWEA Core :: MSWEA Runner
- Purpose: Executes guard scripts with standardized evidence capture and exit handling.
- Canonical entrypoints: python3 scripts/tools/mswea_runner_v2.py --guard-path <guard>
- Inputs/Outputs: Guard path, repo root, optional env flags. / Runner stdout logs and exit code.
- Writes: Runner log output files when configured by guards.
- Dependencies: python3, bash.
- Evidence expectations: Exit code 0 with guard stdout preserved in runner logs.
- Registry status: REGISTER (Primary guard execution entrypoint on MAC_A.)
- Paths (count=1):
```text
scripts/tools/mswea_runner_v2.py
```

### MSWEA Core :: Local Exec Suite
- Purpose: Handles local execution workflow for MAC_A, including enqueue and launchagent helpers.
- Canonical entrypoints: bash scripts/guards/mswea_local_exec_001_v1_run_all.sh, python3 scripts/tools/mswea_local_exec_v1.py
- Inputs/Outputs: Local config, repo root, CLI args. / STDOUT instructions and exit code.
- Writes: Local execution queue directories and optional launchagent plist outputs.
- Dependencies: python3, bash.
- Evidence expectations: Exit code 0 with expected instruction lines (launchctl/cron hints).
- Registry status: REGISTER (MAC_A-only execution entrypoints invoked by guards.)
- Paths (count=14):
```text
scripts/guards/mswea_local_exec_001_v1_run_all.sh
scripts/guards/mswea_local_exec_002_v1_run_all.sh
scripts/guards/mswea_local_exec_003_v1_run_all.sh
scripts/guards/mswea_local_exec_004_v1_run_all.sh
scripts/guards/mswea_local_exec_005_v1_run_all.sh
scripts/guards/mswea_local_exec_006_v1_run_all.sh
scripts/guards/mswea_local_exec_007_v1_run_all.sh
scripts/guards/mswea_local_exec_008_v1_run_all.sh
scripts/guards/mswea_local_exec_009_v1_run_all.sh
scripts/guards/mswea_local_exec_010_v1_run_all.sh
scripts/tools/mswea_local_exec_enqueue_v1.py
scripts/tools/mswea_local_exec_install_launchagent_v1.py
scripts/tools/mswea_local_exec_uninstall_launchagent_v1.py
scripts/tools/mswea_local_exec_v1.py
```

### MSWEA Core :: Weekly Scheduler Suite
- Purpose: Generates weekly reports and scheduling helpers for MAC_A.
- Canonical entrypoints: python3 scripts/tools/mswea_weekly_report_v1.py, python3 scripts/tools/mswea_weekly_scheduler_v1.py
- Inputs/Outputs: Repo root, schedule config, CLI flags. / STDOUT, report artifacts.
- Writes: Artifacts under repo artifacts/ and schedule output paths.
- Dependencies: python3.
- Evidence expectations: Exit code 0 with report or schedule outputs.
- Registry status: REGISTER (Local scheduling tools are mechanization entrypoints.)
- Paths (count=5):
```text
scripts/tools/mswea_weekly_install_launchagent_v1.py
scripts/tools/mswea_weekly_report_v1.py
scripts/tools/mswea_weekly_schedule_plan_v1.py
scripts/tools/mswea_weekly_scheduler_v1.py
scripts/tools/mswea_weekly_uninstall_launchagent_v1.py
```

### MSWEA Core :: MSWEA Doctor/Status Tools
- Purpose: Provides diagnostic and status output for local MSWEA environment health.
- Canonical entrypoints: python3 scripts/tools/mswea_doctor_v1.py, python3 scripts/tools/mswea_status_v1.py
- Inputs/Outputs: Repo root, environment. / STDOUT health/status lines and exit code.
- Writes: None expected beyond temp files.
- Dependencies: python3.
- Evidence expectations: Exit code 0 with expected status lines (Modules/Blocked/Ledger).
- Registry status: REGISTER (Diagnostic tools invoked by guards and operators.)
- Paths (count=3):
```text
scripts/guards/mswea_doctor_001_v1_run_all.sh
scripts/tools/mswea_doctor_v1.py
scripts/tools/mswea_status_v1.py
```

### MSWEA Core :: Task Registry/Map Utilities
- Purpose: Validates and syncs task registry metadata and reconciliation outputs.
- Canonical entrypoints: python3 scripts/tools/mswea_taskmap_reconciliation_v1.py --registry <path>, python3 scripts/tools/mswea_factory_task_registry_sync_v1.py --factory-root <factory_root>
- Inputs/Outputs: Task registry JSON, repo root, factory root. / STDOUT reconciliation status and exit code.
- Writes: Registry sync outputs and temp artifacts.
- Dependencies: python3, json tooling.
- Evidence expectations: Exit code 0 with reconciliation PASS markers.
- Registry status: REGISTER (Guard-driven mechanization for task registry validation.)
- Paths (count=3):
```text
scripts/guards/mswea_taskmap_reconciliation_v1_run_all.sh
scripts/tools/mswea_factory_task_registry_sync_v1.py
scripts/tools/mswea_taskmap_reconciliation_v1.py
```

### GitStation :: GitStation Utilities
- Purpose: Enforces GitStation policies and repair flows for repo state.
- Canonical entrypoints: bash scripts/tools/mswea_gitstation_enable_rerere_v1.sh, bash scripts/guards/mswea_git_station_preflight_001_v1_run_all.sh
- Inputs/Outputs: Repo root, git config, CLI args. / STDOUT policy checks and exit code.
- Writes: Git config changes and potential repo repairs.
- Dependencies: bash, git, python3.
- Evidence expectations: Exit code 0 with policy check confirmations.
- Registry status: UNKNOWN (Potentially invoked by guards; requires binding confirmation.)
- Paths (count=6):
```text
scripts/guards/mswea_git_station_preflight_001_v1_run_all.sh
scripts/guards/mswea_git_write_impl_001_v1_run_all.sh
scripts/guards/mswea_git_write_impl_002_v1_run_all.sh
scripts/tools/mswea_git_write_fix_pack_v1.sh
scripts/tools/mswea_gitstation_doctor_fix_v1.py
scripts/tools/mswea_gitstation_enable_rerere_v1.sh
```

### Tools :: NS UX Validators
- Purpose: Validates UX-related snapshot/model integrity and schema rules.
- Canonical entrypoints: python3 scripts/tools/ns_ux_200_language_validator_v1.py, bash scripts/guards/ns_ops_ns_ux_200_language_guard_v1_run_all.sh
- Inputs/Outputs: Repo files, guard-specific args. / STDOUT validator results and exit code.
- Writes: None expected beyond temp pycache (via PYTHONPYCACHEPREFIX).
- Dependencies: python3, rg.
- Evidence expectations: Exit code 0; validators emit PASS/OK markers when defined.
- Registry status: REGISTER (Guard-invoked validators executed on MAC_A.)
- Paths (count=79):
```text
scripts/guards/ns_ops_ns_ux_201_validator_v1_run_all.sh
scripts/guards/ns_ops_ns_ux_202_validator_v1_run_all.sh
scripts/guards/ns_ops_ns_ux_203_validator_v1_run_all.sh
scripts/guards/ns_ops_ns_ux_204_validator_v1_run_all.sh
scripts/guards/ns_ops_ns_ux_205_validator_v1_run_all.sh
scripts/guards/ns_ops_ns_ux_206_validator_v1_run_all.sh
scripts/guards/ns_ops_ns_ux_207_validator_v1_run_all.sh
scripts/guards/ns_ops_ns_ux_208_validator_v1_run_all.sh
scripts/guards/ns_ops_ns_ux_209_validator_v1_run_all.sh
scripts/guards/ns_ops_ns_ux_210_validator_v1_run_all.sh
scripts/guards/ns_ops_ns_ux_211_validator_v1_run_all.sh
scripts/guards/ns_ops_ns_ux_212_validator_v1_run_all.sh
scripts/guards/ns_ops_ns_ux_213_validator_v1_run_all.sh
scripts/guards/ns_ops_ns_ux_214_validator_v1_run_all.sh
scripts/guards/ns_ops_ns_ux_215_validator_v1_run_all.sh
scripts/guards/ns_ops_ns_ux_216_validator_v1_run_all.sh
scripts/guards/ns_ops_ns_ux_217_validator_v1_run_all.sh
scripts/guards/ns_ops_ns_ux_218_validator_v1_run_all.sh
scripts/guards/ns_ops_ns_ux_219_validator_v1_run_all.sh
scripts/guards/ns_ops_ns_ux_220_validator_v1_run_all.sh
... (see stdout for full list)
```

### Tools :: NS Ops Validators
- Purpose: Ops validation for read-latest, tag coverage, and policy pack checks.
- Canonical entrypoints: python3 scripts/tools/read_latest_p3_validator_v1.py, bash scripts/guards/ns_ops_module_tag_coverage_validator_v1_run_all.sh
- Inputs/Outputs: Repo files, validator args. / STDOUT validator results and exit code.
- Writes: None expected beyond temp pycache.
- Dependencies: python3, rg.
- Evidence expectations: Exit code 0 with validator stdout markers.
- Registry status: REGISTER (Guard-invoked operational validators on MAC_A.)
- Paths (count=73):
```text
scripts/guards/ns_ops_freeze_p0_tag_check_v1_run_all.sh
scripts/guards/ns_ops_merge_prep_main_p0_v1_run_all.sh
scripts/guards/ns_ops_module_tag_coverage_validator_v1_run_all.sh
scripts/guards/ns_ops_mswea_gov_repo_branch_adopt_004_v1_run_all.sh
scripts/guards/ns_ops_mswea_gov_repo_branch_val_002_v1_run_all.sh
scripts/guards/ns_ops_mswea_mainline_docs_smoke_v1_run_all.sh
scripts/guards/ns_ops_mswea_mainline_smoke_v1_run_all.sh
scripts/guards/ns_ops_mswea_taskcard_snippet_smoke_v1_run_all.sh
scripts/guards/ns_ops_ns_ux_200_language_guard_v1_run_all.sh
scripts/guards/ns_ops_ns_ux_201_validator_v1_run_all.sh
scripts/guards/ns_ops_ns_ux_202_validator_v1_run_all.sh
scripts/guards/ns_ops_ns_ux_203_validator_v1_run_all.sh
scripts/guards/ns_ops_ns_ux_204_validator_v1_run_all.sh
scripts/guards/ns_ops_ns_ux_205_validator_v1_run_all.sh
scripts/guards/ns_ops_ns_ux_206_validator_v1_run_all.sh
scripts/guards/ns_ops_ns_ux_207_validator_v1_run_all.sh
scripts/guards/ns_ops_ns_ux_208_validator_v1_run_all.sh
scripts/guards/ns_ops_ns_ux_209_validator_v1_run_all.sh
scripts/guards/ns_ops_ns_ux_210_validator_v1_run_all.sh
scripts/guards/ns_ops_ns_ux_211_validator_v1_run_all.sh
... (see stdout for full list)
```

### Tools :: NS Eval / PE / System Guards
- Purpose: Executes evaluation, PE, system, automation, and domain-specific guard checks.
- Canonical entrypoints: bash scripts/guards/ns_eval_004_delta_io_v1_run_all.sh, bash scripts/guards/ns_pe_911_impl_full_loop_v1_run_all.sh
- Inputs/Outputs: Repo root, test inputs, env vars. / STDOUT guard results and exit code.
- Writes: Temp pycache under /tmp when configured.
- Dependencies: bash, python3, pytest (where referenced).
- Evidence expectations: Exit code 0 with guard PASS markers.
- Registry status: REGISTER (Guard entrypoints used in MAC_A validation flow.)
- Paths (count=23):
```text
scripts/guards/ns_auto_002_queue_runner_v1_run_all.sh
scripts/guards/ns_auto_003_pr_drafter_v1_run_all.sh
scripts/guards/ns_eval_002_impl_v1_run_all.sh
scripts/guards/ns_eval_003_canonical_paths_v1_run_all.sh
scripts/guards/ns_eval_003_delta_constants_v1_run_all.sh
scripts/guards/ns_eval_003_impl_v4_run_all.sh
scripts/guards/ns_eval_004_delta_algorithm_v1_run_all.sh
scripts/guards/ns_eval_004_delta_io_v1_run_all.sh
scripts/guards/ns_eval_004_delta_weights_v1_run_all.sh
scripts/guards/ns_eval_004_impl_v1_run_all.sh
scripts/guards/ns_pe_010_delta_hotcore_ssot_v1_run_all.sh
scripts/guards/ns_pe_010_impl_hotcore_v1_run_all.sh
scripts/guards/ns_pe_900_canonicalpaths_v1_run_all.sh
scripts/guards/ns_pe_909_delta_e2e_dependencies_v1_run_all.sh
scripts/guards/ns_pe_910_impl_snapshotrenderer_v1_run_all.sh
scripts/guards/ns_pe_911_e2e_fullloop_v1_run_all.sh
scripts/guards/ns_pe_911_impl_full_loop_v1_run_all.sh
scripts/guards/ns_pe_912_e2e_fullloop_wire_hotcore_v1_run_all.sh
scripts/guards/ns_rag_920_canonicalpaths_guard_v1_run_all.sh
scripts/guards/ns_se_930_canonicalpaths_guard_v1_run_all.sh
... (see stdout for full list)
```

### MSWEA Core :: Governance Contracts
- Purpose: Defines governance contracts, schemas, and SSOT policies used by guards/tools.
- Canonical entrypoints: (non-executable documentation)
- Inputs/Outputs: N/A / N/A
- Writes: None (docs only).
- Dependencies: N/A
- Evidence expectations: N/A (reference docs).
- Registry status: EXCLUDE (Documentation only; not mechanization entrypoints.)
- Paths (count=41):
```text
docs/mswea/contracts/agent_execution_boundary_ssot_v1.md
docs/mswea/contracts/agent_output_lint_policy_v1.md
docs/mswea/contracts/assumption_registry_ssot_v1.md
docs/mswea/contracts/blocked_taxonomy_v1.md
docs/mswea/contracts/codex_failure_policy_v1.md
docs/mswea/contracts/codex_job_packet_ssot_v1.md
docs/mswea/contracts/codex_taskcard_execution_ssot_v1.md
docs/mswea/contracts/codex_taskcard_header_ssot_v1.md
docs/mswea/contracts/evidence_pack_contract_v2.md
docs/mswea/contracts/execbit_policy_ssot_v1.md
docs/mswea/contracts/factory_codex_governance_batch_tag_policy_v1.md
docs/mswea/contracts/factory_guard_exec_policy_v1.md
docs/mswea/contracts/factory_patch_delivery_ssot_v1.md
docs/mswea/contracts/factory_registry_ssot_v1.md
docs/mswea/contracts/factory_registry_ssot_v2.md
docs/mswea/contracts/factory_seal_request_ready_json_ssot_v1.md
docs/mswea/contracts/factory_seal_request_schema_v1.md
docs/mswea/contracts/factory_station_pool_policy_v1.md
docs/mswea/contracts/factory_workspace_hygiene_ssot_v1.md
docs/mswea/contracts/guard_manifest_schema_v1.md
... (see stdout for full list)
```

### Novel Repo Modules :: Module Maps (Novel System)
- Purpose: Module maps and reconciliation/canonical path references for novel system modules.
- Canonical entrypoints: (non-executable documentation)
- Inputs/Outputs: N/A / N/A
- Writes: None (docs only).
- Dependencies: N/A
- Evidence expectations: N/A (reference docs).
- Registry status: EXCLUDE (Documentation only; not mechanization entrypoints.)
- Paths (count=18):
```text
docs/module_maps/module10_dbqa_reconciliation_v1.md
docs/module_maps/module11_multichat_reconciliation_v1.md
docs/module_maps/module12_writingdesk_consume_snapshot_paths_v1.md
docs/module_maps/module12_writingdesk_consume_snapshot_v1.md
docs/module_maps/module12_writingdesk_reconciliation_v1.md
docs/module_maps/module1_data_reconciliation_v1.md
docs/module_maps/module2_template_reconciliation_v1.md
docs/module_maps/module3_orchestrator_canonical_paths_v1.md
docs/module_maps/module3_orchestrator_reconciliation_v1.md
docs/module_maps/module4_storyengine_canonical_paths_v1.md
docs/module_maps/module4_storyengine_reconciliation_v1.md
docs/module_maps/module5_evaluator_completion_v1.md
docs/module_maps/module5_evaluator_reconciliation_v1.md
docs/module_maps/module6_promptengine_canonical_paths_v1.md
docs/module_maps/module6_promptengine_reconciliation_v1.md
docs/module_maps/module7_character_reconciliation_v1.md
docs/module_maps/module8_worldbook_reconciliation_v1.md
docs/module_maps/module9_debug_reconciliation_v1.md
```

### Tools :: Plane Writeback
- Purpose: Handles remote writeback to plane (MAC_B/remote workflows).
- Canonical entrypoints: python3 scripts/tools/plane_writeback_v1.py <args>
- Inputs/Outputs: Plane repo root, payloads. / STDOUT and remote writeback effects.
- Writes: Remote/Plane writeback; not allowed on MAC_A.
- Dependencies: python3, SSH/remote tooling (if invoked).
- Evidence expectations: Exit code 0 with writeback stdout confirmation.
- Registry status: EXCLUDE (MAC_B-only/remote execution path; prohibited for MAC_A registry.)
- Paths (count=1):
```text
scripts/tools/plane_writeback_v1.py
```

## Must-keep modules (Top 10)
- Factory Guard Suite
- Factory Tools Core
- Factory Seal Pipeline
- MSWEA Runner
- Local Exec Suite
- Weekly Scheduler Suite
- MSWEA Doctor/Status Tools
- Task Registry/Map Utilities
- NS UX Validators
- NS Ops Validators

## Must-isolate/delete candidates (Top 10)
- Plane Writeback
- GitStation Utilities
- Factory Tools Core (write-affecting subsets: registry migrate/patch delivery)
- Factory Seal Pipeline (writes artifacts/receipts)
- Local Exec Suite (launchagent installers)
- Weekly Scheduler Suite (launchagent installers)
- MSWEA Runner (execs arbitrary guards)
- Gate Scripts (routing control)
- MSWEA Doctor/Status Tools (can enumerate env state)
- Task Registry/Map Utilities (registry sync)

## Deep-dive shortlist
- scripts/tools/plane_writeback_v1.py (remote writeback risk)
- scripts/tools/mswea_factory_registry_migrate_v2.py (registry mutation)
- scripts/tools/mswea_factory_make_patch_and_ready_v2.py (patch creation)
- scripts/tools/mswea_factory_make_patch_and_ready_v3.py (patch creation)
- scripts/tools/mswea_factory_daemon_v1.py (daemon execution)
- scripts/tools/mswea_factory_daemon_launchagent_gen_v1.py (launchagent generation)
- scripts/tools/mswea_factory_hooks_install_v1.py (git hook writes)
- scripts/tools/mswea_gitstation_doctor_fix_v1.py (git repair writes)
- scripts/tools/mswea_local_exec_install_launchagent_v1.py (launchagent install)
- scripts/tools/mswea_weekly_install_launchagent_v1.py (launchagent install)
