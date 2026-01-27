# P6-2e-A MAC_A mechanization inventory v1

## Summary
- Total candidate entrypoints: 462
- Recommended to register: 422
- Recommended to exclude: 40

## Table: Candidate Entrypoints
| path | type | execution_role | called_by | recommended_action | reason |
| --- | --- | --- | --- | --- | --- |
| scripts/guards/factory_098_codex_job_packet_ssot_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/factory_099_taskcard_renderer_ssot_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/factory_100_auto_fix_job_emitter_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/factory_100_openspec_proposal_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/factory_101_codex_cli_receipt_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/factory_102_single_task_autoloop_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/factory_seal_pipeline_entry_alias_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/factory_seal_request_consumer_entry_resolver_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/infra_p6_2a_openspec_change_proposal_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/infra_p6_2b_batch_execute_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_040_dedup_entry_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_dev_env_hardening_ssot_001_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_dist_001_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_docs_reloc_001_v2_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_doctor_001_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_execbit_gate_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_factory_001_ssot_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_factory_002_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_factory_003_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_factory_004_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_factory_005_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_factory_006_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_factory_007_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_factory_008_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_factory_009_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_factory_010_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_factory_011_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_factory_012_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_factory_013_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_factory_014_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_factory_015_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_factory_016_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_factory_017_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_factory_018_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_factory_019_boundary_enforce_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_factory_020_descriptor_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_factory_021_inbox_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_factory_022_delayed_window_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_factory_023_agent_output_lint_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_factory_024_agent_metrics_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_factory_025_approval_packet_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_factory_026_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_factory_027_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_factory_028_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_factory_038_impl_001_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_factory_039_impl_001_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_factory_039_receipt_001_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_factory_039a_impl_001_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_factory_039a_receipt_001_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_factory_040_impl_001_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_factory_041_impl_001_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_factory_042_impl_001_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_factory_043_impl_001_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_factory_044_impl_001_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_factory_045_impl_001_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_factory_046_impl_001_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_factory_047_impl_001_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_factory_048_impl_001_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_factory_048a_ssot_001_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_factory_049_impl_001_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_factory_050_impl_001_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_factory_051_impl_001_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_factory_052_impl_001_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_factory_053_impl_001_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_factory_054_impl_001_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_factory_055_impl_001_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_factory_056_impl_001_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_factory_072_builder_clean_gate_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_factory_073_builder_entry_gate_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_factory_074_impl_001_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_factory_075_impl_001_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_factory_076_impl_001_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_factory_080_codex_mode_guard_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_factory_081_forbidden_path_guard_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_factory_082_scope_lock_guard_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_factory_083_output_contract_guard_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_factory_084_registry_runtime_isolation_guard_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_factory_086_impl_001_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_factory_087_impl_001_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_factory_088_impl_001_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_factory_090_impl_001_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_factory_091_impl_001_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_factory_092_impl_001_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_factory_093_impl_001_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_factory_094_impl_001_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_factory_095_impl_001_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_factory_096_impl_001_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_factory_097_impl_001_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_factory_preflight_gate_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_factory_server_ci_gate_smoke_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_factory_v1_1_openspec_validate_001_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_factory_v1_2_openspec_validate_001_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_factory_v1_3_openspec_validate_001_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_factory_v1_4_openspec_validate_001_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_factory_v1_5_openspec_validate_001_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_factory_v2_0_openspec_validate_001_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_factory_v2_2_openspec_validate_001_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_factory_v2_6_seal_worker_feedback_openspec_validate_001_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_git_station_preflight_001_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_git_write_impl_001_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_git_write_impl_002_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_gitignore_drift_guard_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_gov_preflight_entry_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_gov_repo_branch_001_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_gov_repo_branch_002_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_gov_repo_branch_adopt_003_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_gov_repo_branch_val_001_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_hooks_research_gate_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_hooks_smoke_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_init_001_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_legacy_boundary_guard_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_local_exclude_smoke_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_local_exec_001_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_local_exec_002_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_local_exec_003_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_local_exec_004_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_local_exec_005_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_local_exec_006_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_local_exec_007_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_local_exec_008_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_local_exec_009_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_local_exec_010_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_openspec_taskcard_generation_policy_v2_proposal_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_p0_blue_001_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_p0_con_001_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_p0_con_002_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_p0_con_003_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_p0_con_004_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_p0_con_005_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_p0_con_006_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_p0_con_007_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_p0_std_001_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_p1_core_001_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_p1_core_002_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_p1_core_003_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_p1_core_004_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_p1_core_005_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_p1_root_ssot_001_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_p1_std_test_addopts_001_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_p2_adp_ns_impl_001_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_p2_adp_ns_spec_001_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_p2_int_ns_workflow_001_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_p3_impl_001_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_p3_impl_002_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_p3_impl_003_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_p3_impl_010_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_p3_impl_011_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_p4_impl_001_v2_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_p4_impl_002_v2_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_p4_impl_003_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_p4_std_001_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_p5_con_001_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_p5_impl_001_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_p5_impl_002_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_p5_impl_003_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_p5_impl_004_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_reloc_root_decide_001_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_roadmap_r0_001_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_roadmap_r0_002_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_roadmap_r0_003_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_roadmap_r10_001_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_roadmap_r10_002_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_roadmap_r10_003_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_roadmap_r10_004_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_roadmap_r10_005_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_roadmap_r1_001_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_roadmap_r1_002_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_roadmap_r1_003_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_roadmap_r1_004_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_roadmap_r2_001_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_roadmap_r3_001_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_roadmap_r4_001_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_roadmap_r4_002_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_roadmap_r5_001_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_roadmap_r5_002_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_roadmap_r5_003_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_roadmap_r5_004_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_roadmap_r6_001_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_roadmap_r6_002_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_roadmap_r6_003_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_roadmap_r7_001_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_roadmap_r7_002_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_roadmap_r7_003_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_roadmap_r7_004_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_roadmap_r8_001_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_roadmap_r8_002_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_roadmap_r8_003_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_roadmap_r8_004_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_roadmap_r8_005_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_roadmap_r9_001_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_roadmap_r9_002_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_roadmap_r9_003_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_roadmap_r9_004_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_roadmap_r9_005_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_roadmap_status_smoke_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_split_exec_001_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_split_plan_001_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_split_tool_001_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_taskcard_generation_policy_v2_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_taskmap_reconciliation_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/mswea_workspace_roots_guard_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/ns_auto_002_queue_runner_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/ns_auto_003_pr_drafter_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/ns_eval_002_impl_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/ns_eval_003_canonical_paths_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/ns_eval_003_delta_constants_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/ns_eval_003_impl_v4_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/ns_eval_004_delta_algorithm_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/ns_eval_004_delta_io_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/ns_eval_004_delta_weights_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/ns_eval_004_impl_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/ns_evidence_meta_guard_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/ns_gov_codex_preflight_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/ns_gov_evidence_reply_pack_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/ns_gov_freeze_task_no_reply_pack_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/ns_gov_gx_preflight_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/ns_gov_gx_prefreeze_guard_v1.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/ns_gov_mswea_gov_repo_branch_adopt_005_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/ns_gov_mswea_gov_repo_branch_val_003_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/ns_know_110_decomp_template_pack_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/ns_know_111_asset_phase_entrypoint_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/ns_ops_freeze_p0_tag_check_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/ns_ops_merge_prep_main_p0_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/ns_ops_module_tag_coverage_validator_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/ns_ops_mswea_gov_repo_branch_adopt_004_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/ns_ops_mswea_gov_repo_branch_val_002_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/ns_ops_mswea_mainline_docs_smoke_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/ns_ops_mswea_mainline_smoke_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/ns_ops_mswea_taskcard_snippet_smoke_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/ns_ops_ns_ux_200_language_guard_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/ns_ops_ns_ux_201_validator_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/ns_ops_ns_ux_202_validator_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/ns_ops_ns_ux_203_validator_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/ns_ops_ns_ux_204_validator_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/ns_ops_ns_ux_205_validator_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/ns_ops_ns_ux_206_validator_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/ns_ops_ns_ux_207_validator_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/ns_ops_ns_ux_208_validator_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/ns_ops_ns_ux_209_validator_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/ns_ops_ns_ux_210_validator_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/ns_ops_ns_ux_211_validator_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/ns_ops_ns_ux_212_validator_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/ns_ops_ns_ux_213_validator_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/ns_ops_ns_ux_214_validator_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/ns_ops_ns_ux_215_validator_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/ns_ops_ns_ux_216_validator_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/ns_ops_ns_ux_217_validator_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/ns_ops_ns_ux_218_validator_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/ns_ops_ns_ux_219_validator_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/ns_ops_ns_ux_220_validator_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/ns_ops_ns_ux_221_validator_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/ns_ops_ns_ux_222_validator_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/ns_ops_ns_ux_223_validator_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/ns_ops_ns_ux_224_validator_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/ns_ops_ns_ux_225_validator_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/ns_ops_ns_ux_226_validator_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/ns_ops_ns_ux_227_validator_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/ns_ops_ns_ux_228_validator_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/ns_ops_ns_ux_229_validator_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/ns_ops_ns_ux_230_validator_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/ns_ops_ns_ux_231_validator_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/ns_ops_ns_ux_232_validator_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/ns_ops_ns_ux_233_validator_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/ns_ops_ns_ux_234_validator_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/ns_ops_ns_ux_235_validator_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/ns_ops_ns_ux_236_validator_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/ns_ops_ns_ux_237_validator_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/ns_ops_ns_ux_238_validator_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/ns_ops_ns_ux_239_validator_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/ns_ops_p0_autotest_auto_retag_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/ns_ops_p0_demo_writingdesk_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/ns_ops_p0_gate_add_ux125_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/ns_ops_p0_retag_and_gate_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/ns_ops_p3_p4_policy_pack_smoke_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/ns_ops_p4_author_visible_gate_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/ns_ops_p4_chat_gate_smoke_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/ns_ops_p4_explain_gate_smoke_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/ns_ops_p4_policy_pack_smoke_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/ns_ops_p4_voice_gate_smoke_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/ns_ops_p4_writingdesk_gate_smoke_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/ns_ops_p5_runtime_observe_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/ns_ops_p6_batch_run_all_v1.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/ns_ops_p6_feedback_observe_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/ns_ops_p6_phase1_batch_run_all_v1.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/ns_ops_p6_phase1_observe_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/ns_ops_read_latest_p2_validator_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/ns_ops_read_latest_p3_validator_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/ns_ops_read_latest_p3_validator_vrules_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/ns_ops_read_latest_p3_vrules_guard_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/ns_ops_retag_in_freeze_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/ns_ops_tag_to_module_mapping_validator_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/ns_p0_autotest_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/ns_p0_delivery_gate_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/ns_pe_010_delta_hotcore_ssot_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/ns_pe_010_impl_hotcore_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/ns_pe_900_canonicalpaths_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/ns_pe_909_delta_e2e_dependencies_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/ns_pe_910_impl_snapshotrenderer_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/ns_pe_911_e2e_fullloop_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/ns_pe_911_impl_full_loop_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/ns_pe_912_e2e_fullloop_wire_hotcore_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/ns_rag_920_canonicalpaths_guard_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/ns_se_930_canonicalpaths_guard_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/ns_sys_911_ci_dispatch_smoke_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/ns_sys_agent_041_runner_bridge_smoke_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/ns_sys_agent_050_killswitch_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/ns_ux_120_consume_snapshot_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/ns_ux_121_consume_snapshot_impl_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/ns_ux_121_delta_canonicalpaths_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/ns_ux_122_consume_snapshot_api_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/ns_ux_123_snapshot_viewmodel_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/ns_ux_124_minimal_view_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/ns_ux_125_e2e_smoke_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/ns_ux_126_prompt_blocks_inspect_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/ns_ux_127_prompt_blocks_inspect_ui_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/guards/ns_ux_156_writingdesk_api_readlatest_smoke_v1_run_all.sh | guard | MAC_A_FACTORY | guard runner / operator | REGISTER | Guard entrypoint executed on MAC_A_FACTORY; failure blocks gate or TaskCard flow. |
| scripts/tools/.DS_Store | tool | MAC_A_FACTORY | n/a | EXCLUDE | Non-executable artifact, not a mechanization entrypoint. |
| scripts/tools/__init__.py | tool | MAC_A_FACTORY | n/a | EXCLUDE | Package marker, not an executable entrypoint. |
| scripts/tools/asset_phase_entrypoint_v1.py | tool | MAC_A_FACTORY | scripts/guards/* (rg hits in stdout) | REGISTER | Invoked by guard(s) in MAC_A flows; failure blocks guard execution. |
| scripts/tools/build_decomp_template_pack_v1.py | tool | MAC_A_FACTORY | scripts/guards/* (rg hits in stdout) | REGISTER | Invoked by guard(s) in MAC_A flows; failure blocks guard execution. |
| scripts/tools/emit_sealed_payload_v1.sh | tool | MAC_A_FACTORY | scripts/guards/* (rg hits in stdout) | REGISTER | Invoked by guard(s) in MAC_A flows; failure blocks guard execution. |
| scripts/tools/idempotency_drift_check_v1.py | tool | MAC_A_FACTORY | not referenced in guard/entry/exec scan | EXCLUDE | No guard/entry/exec reference found; keep out of registry until explicitly bound. |
| scripts/tools/module_tag_coverage_validator_v1.py | tool | MAC_A_FACTORY | scripts/guards/* (rg hits in stdout) | REGISTER | Invoked by guard(s) in MAC_A flows; failure blocks guard execution. |
| scripts/tools/mswea_040_canonical_key_v1.py | tool | MAC_A_FACTORY | scripts/guards/* (rg hits in stdout) | REGISTER | Invoked by guard(s) in MAC_A flows; failure blocks guard execution. |
| scripts/tools/mswea_040_dedup_entry_probe_v1.py | tool | MAC_A_FACTORY | not referenced in guard/entry/exec scan | EXCLUDE | No guard/entry/exec reference found; keep out of registry until explicitly bound. |
| scripts/tools/mswea_040_entry_dedup_v1.py | tool | MAC_A_FACTORY | scripts/guards/* (rg hits in stdout) | REGISTER | Invoked by guard(s) in MAC_A flows; failure blocks guard execution. |
| scripts/tools/mswea_agent_boundary_check_v1.py | tool | MAC_A_FACTORY | scripts/guards/* (rg hits in stdout) | REGISTER | Invoked by guard(s) in MAC_A flows; failure blocks guard execution. |
| scripts/tools/mswea_agent_inbox_enqueue_v1.py | tool | MAC_A_FACTORY | scripts/guards/* (rg hits in stdout) | REGISTER | Invoked by guard(s) in MAC_A flows; failure blocks guard execution. |
| scripts/tools/mswea_agent_inbox_list_v1.py | tool | MAC_A_FACTORY | scripts/guards/* (rg hits in stdout) | REGISTER | Invoked by guard(s) in MAC_A flows; failure blocks guard execution. |
| scripts/tools/mswea_agent_output_lint_v1.py | tool | MAC_A_FACTORY | scripts/guards/* (rg hits in stdout) | REGISTER | Invoked by guard(s) in MAC_A flows; failure blocks guard execution. |
| scripts/tools/mswea_descriptor_compile_v1.py | tool | MAC_A_FACTORY | scripts/guards/* (rg hits in stdout) | REGISTER | Invoked by guard(s) in MAC_A flows; failure blocks guard execution. |
| scripts/tools/mswea_descriptor_validate_v1.py | tool | MAC_A_FACTORY | not referenced in guard/entry/exec scan | EXCLUDE | No guard/entry/exec reference found; keep out of registry until explicitly bound. |
| scripts/tools/mswea_dispatch_dryrun_v1.py | tool | MAC_A_FACTORY | not referenced in guard/entry/exec scan | EXCLUDE | No guard/entry/exec reference found; keep out of registry until explicitly bound. |
| scripts/tools/mswea_dispatch_exec_v2.py | tool | MAC_A_FACTORY | not referenced in guard/entry/exec scan | EXCLUDE | No guard/entry/exec reference found; keep out of registry until explicitly bound. |
| scripts/tools/mswea_doctor_v1.py | tool | MAC_A_FACTORY | scripts/guards/* (rg hits in stdout) | REGISTER | Invoked by guard(s) in MAC_A flows; failure blocks guard execution. |
| scripts/tools/mswea_export_v1.py | tool | MAC_A_FACTORY | not referenced in guard/entry/exec scan | EXCLUDE | No guard/entry/exec reference found; keep out of registry until explicitly bound. |
| scripts/tools/mswea_factory_102_fixture_builder_v1.py | tool | MAC_A_FACTORY | scripts/guards/* (rg hits in stdout) | REGISTER | Invoked by guard(s) in MAC_A flows; failure blocks guard execution. |
| scripts/tools/mswea_factory_102_single_task_autoloop_v1.py | tool | MAC_A_FACTORY | scripts/guards/* (rg hits in stdout) | REGISTER | Invoked by guard(s) in MAC_A flows; failure blocks guard execution. |
| scripts/tools/mswea_factory_agent_metrics_v1.py | tool | MAC_A_FACTORY | scripts/guards/* (rg hits in stdout) | REGISTER | Invoked by guard(s) in MAC_A flows; failure blocks guard execution. |
| scripts/tools/mswea_factory_apply_window_v1.py | tool | MAC_A_FACTORY | scripts/guards/* (rg hits in stdout) | REGISTER | Invoked by guard(s) in MAC_A flows; failure blocks guard execution. |
| scripts/tools/mswea_factory_apply_window_v2.py | tool | MAC_A_FACTORY | scripts/guards/* (rg hits in stdout) | REGISTER | Invoked by guard(s) in MAC_A flows; failure blocks guard execution. |
| scripts/tools/mswea_factory_approval_packet_read_v1.py | tool | MAC_A_FACTORY | scripts/guards/* (rg hits in stdout) | REGISTER | Invoked by guard(s) in MAC_A flows; failure blocks guard execution. |
| scripts/tools/mswea_factory_approval_packet_render_v1.py | tool | MAC_A_FACTORY | scripts/guards/* (rg hits in stdout) | REGISTER | Invoked by guard(s) in MAC_A flows; failure blocks guard execution. |
| scripts/tools/mswea_factory_bootstrap_wizard_v1.py | tool | MAC_A_FACTORY | scripts/guards/* (rg hits in stdout) | REGISTER | Invoked by guard(s) in MAC_A flows; failure blocks guard execution. |
| scripts/tools/mswea_factory_codex_job_dispatch_v1.py | tool | MAC_A_FACTORY | not referenced in guard/entry/exec scan | EXCLUDE | No guard/entry/exec reference found; keep out of registry until explicitly bound. |
| scripts/tools/mswea_factory_codex_receipt_writer_v1.py | tool | MAC_A_FACTORY | scripts/guards/* (rg hits in stdout) | REGISTER | Invoked by guard(s) in MAC_A flows; failure blocks guard execution. |
| scripts/tools/mswea_factory_codex_result_intake_v1.py | tool | MAC_A_FACTORY | not referenced in guard/entry/exec scan | EXCLUDE | No guard/entry/exec reference found; keep out of registry until explicitly bound. |
| scripts/tools/mswea_factory_conflict_packet_v1.py | tool | MAC_A_FACTORY | scripts/guards/* (rg hits in stdout) | REGISTER | Invoked by guard(s) in MAC_A flows; failure blocks guard execution. |
| scripts/tools/mswea_factory_daemon_launchagent_gen_v1.py | tool | MAC_A_FACTORY | scripts/guards/* (rg hits in stdout) | REGISTER | Invoked by guard(s) in MAC_A flows; failure blocks guard execution. |
| scripts/tools/mswea_factory_daemon_tmux_cmd_v1.py | tool | MAC_A_FACTORY | not referenced in guard/entry/exec scan | EXCLUDE | No guard/entry/exec reference found; keep out of registry until explicitly bound. |
| scripts/tools/mswea_factory_daemon_v1.py | tool | MAC_A_FACTORY | scripts/guards/* (rg hits in stdout) | REGISTER | Invoked by guard(s) in MAC_A flows; failure blocks guard execution. |
| scripts/tools/mswea_factory_dag_export_v1.py | tool | MAC_A_FACTORY | scripts/guards/* (rg hits in stdout) | REGISTER | Invoked by guard(s) in MAC_A flows; failure blocks guard execution. |
| scripts/tools/mswea_factory_dashboard_v2.py | tool | MAC_A_FACTORY | scripts/guards/* (rg hits in stdout) | REGISTER | Invoked by guard(s) in MAC_A flows; failure blocks guard execution. |
| scripts/tools/mswea_factory_decision_aging_v1.py | tool | MAC_A_FACTORY | not referenced in guard/entry/exec scan | EXCLUDE | No guard/entry/exec reference found; keep out of registry until explicitly bound. |
| scripts/tools/mswea_factory_decision_inbox_actions_v1.py | tool | MAC_A_FACTORY | scripts/guards/* (rg hits in stdout) | REGISTER | Invoked by guard(s) in MAC_A flows; failure blocks guard execution. |
| scripts/tools/mswea_factory_decision_inbox_v1.py | tool | MAC_A_FACTORY | scripts/guards/* (rg hits in stdout) | REGISTER | Invoked by guard(s) in MAC_A flows; failure blocks guard execution. |
| scripts/tools/mswea_factory_decision_router_v1.py | tool | MAC_A_FACTORY | scripts/guards/* (rg hits in stdout) | REGISTER | Invoked by guard(s) in MAC_A flows; failure blocks guard execution. |
| scripts/tools/mswea_factory_delayed_apply_window_v1.py | tool | MAC_A_FACTORY | scripts/guards/* (rg hits in stdout) | REGISTER | Invoked by guard(s) in MAC_A flows; failure blocks guard execution. |
| scripts/tools/mswea_factory_fix_job_emitter_v1.py | tool | MAC_A_FACTORY | scripts/guards/* (rg hits in stdout) | REGISTER | Invoked by guard(s) in MAC_A flows; failure blocks guard execution. |
| scripts/tools/mswea_factory_guard_execbit_apply_v1.py | tool | MAC_A_FACTORY | not referenced in guard/entry/exec scan | EXCLUDE | No guard/entry/exec reference found; keep out of registry until explicitly bound. |
| scripts/tools/mswea_factory_healthcheck_v1.py | tool | MAC_A_FACTORY | scripts/guards/* (rg hits in stdout) | REGISTER | Invoked by guard(s) in MAC_A flows; failure blocks guard execution. |
| scripts/tools/mswea_factory_hooks_install_v1.py | tool | MAC_A_FACTORY | scripts/guards/* (rg hits in stdout) | REGISTER | Invoked by guard(s) in MAC_A flows; failure blocks guard execution. |
| scripts/tools/mswea_factory_init_v1.py | tool | MAC_A_FACTORY | scripts/guards/* (rg hits in stdout) | REGISTER | Invoked by guard(s) in MAC_A flows; failure blocks guard execution. |
| scripts/tools/mswea_factory_janitor_v1.py | tool | MAC_A_FACTORY | scripts/guards/* (rg hits in stdout) | REGISTER | Invoked by guard(s) in MAC_A flows; failure blocks guard execution. |
| scripts/tools/mswea_factory_launchagent_gen_v1.py | tool | MAC_A_FACTORY | scripts/guards/* (rg hits in stdout) | REGISTER | Invoked by guard(s) in MAC_A flows; failure blocks guard execution. |
| scripts/tools/mswea_factory_make_patch_and_ready_v1.py | tool | MAC_A_FACTORY | scripts/guards/* (rg hits in stdout) | REGISTER | Invoked by guard(s) in MAC_A flows; failure blocks guard execution. |
| scripts/tools/mswea_factory_make_patch_and_ready_v2.py | tool | MAC_A_FACTORY | scripts/guards/* (rg hits in stdout) | REGISTER | Invoked by guard(s) in MAC_A flows; failure blocks guard execution. |
| scripts/tools/mswea_factory_make_patch_and_ready_v3.py | tool | MAC_A_FACTORY | not referenced in guard/entry/exec scan | EXCLUDE | No guard/entry/exec reference found; keep out of registry until explicitly bound. |
| scripts/tools/mswea_factory_metrics_v1.py | tool | MAC_A_FACTORY | scripts/guards/* (rg hits in stdout) | REGISTER | Invoked by guard(s) in MAC_A flows; failure blocks guard execution. |
| scripts/tools/mswea_factory_project_type_resolver_v1.py | tool | MAC_A_FACTORY | not referenced in guard/entry/exec scan | EXCLUDE | No guard/entry/exec reference found; keep out of registry until explicitly bound. |
| scripts/tools/mswea_factory_receipt_router_v1.py | tool | MAC_A_FACTORY | not referenced in guard/entry/exec scan | EXCLUDE | No guard/entry/exec reference found; keep out of registry until explicitly bound. |
| scripts/tools/mswea_factory_register_project_v1.py | tool | MAC_A_FACTORY | scripts/guards/* (rg hits in stdout) | REGISTER | Invoked by guard(s) in MAC_A flows; failure blocks guard execution. |
| scripts/tools/mswea_factory_registry_migrate_v2.py | tool | MAC_A_FACTORY | scripts/guards/* (rg hits in stdout) | REGISTER | Invoked by guard(s) in MAC_A flows; failure blocks guard execution. |
| scripts/tools/mswea_factory_runtime_queue_builder_v1.py | tool | MAC_A_FACTORY | not referenced in guard/entry/exec scan | EXCLUDE | No guard/entry/exec reference found; keep out of registry until explicitly bound. |
| scripts/tools/mswea_factory_seal_exec_v1.py | tool | MAC_A_FACTORY | scripts/guards/* (rg hits in stdout) | REGISTER | Invoked by guard(s) in MAC_A flows; failure blocks guard execution. |
| scripts/tools/mswea_factory_seal_feedback_v1.py | tool | MAC_A_FACTORY | scripts/guards/* (rg hits in stdout) | REGISTER | Invoked by guard(s) in MAC_A flows; failure blocks guard execution. |
| scripts/tools/mswea_factory_seal_gate_orchestrator_v1.py | tool | MAC_A_FACTORY | scripts/guards/* (rg hits in stdout) | REGISTER | Invoked by guard(s) in MAC_A flows; failure blocks guard execution. |
| scripts/tools/mswea_factory_seal_inbox_v1.py | tool | MAC_A_FACTORY | scripts/guards/* (rg hits in stdout) | REGISTER | Invoked by guard(s) in MAC_A flows; failure blocks guard execution. |
| scripts/tools/mswea_factory_seal_pipeline_entry_alias_v1.py | tool | MAC_A_FACTORY | scripts/guards/* (rg hits in stdout) | REGISTER | Invoked by guard(s) in MAC_A flows; failure blocks guard execution. |
| scripts/tools/mswea_factory_seal_request_from_codex_result_v1.py | tool | MAC_A_FACTORY | not referenced in guard/entry/exec scan | EXCLUDE | No guard/entry/exec reference found; keep out of registry until explicitly bound. |
| scripts/tools/mswea_factory_seal_request_schema_v1.py | tool | MAC_A_FACTORY | not referenced in guard/entry/exec scan | EXCLUDE | No guard/entry/exec reference found; keep out of registry until explicitly bound. |
| scripts/tools/mswea_factory_seal_state_models_v1.py | tool | MAC_A_FACTORY | not referenced in guard/entry/exec scan | EXCLUDE | No guard/entry/exec reference found; keep out of registry until explicitly bound. |
| scripts/tools/mswea_factory_seal_worker_v1.py | tool | MAC_A_FACTORY | scripts/guards/* (rg hits in stdout) | REGISTER | Invoked by guard(s) in MAC_A flows; failure blocks guard execution. |
| scripts/tools/mswea_factory_self_execution_enforcer_v1.py | tool | MAC_A_FACTORY | not referenced in guard/entry/exec scan | EXCLUDE | No guard/entry/exec reference found; keep out of registry until explicitly bound. |
| scripts/tools/mswea_factory_self_healthcheck_v1.py | tool | MAC_A_FACTORY | not referenced in guard/entry/exec scan | EXCLUDE | No guard/entry/exec reference found; keep out of registry until explicitly bound. |
| scripts/tools/mswea_factory_self_roadmap_import_v1.py | tool | MAC_A_FACTORY | scripts/guards/* (rg hits in stdout) | REGISTER | Invoked by guard(s) in MAC_A flows; failure blocks guard execution. |
| scripts/tools/mswea_factory_server_hook_install_v1.py | tool | MAC_A_FACTORY | scripts/guards/* (rg hits in stdout) | REGISTER | Invoked by guard(s) in MAC_A flows; failure blocks guard execution. |
| scripts/tools/mswea_factory_station_pool_v1.py | tool | MAC_A_FACTORY | scripts/guards/* (rg hits in stdout) | REGISTER | Invoked by guard(s) in MAC_A flows; failure blocks guard execution. |
| scripts/tools/mswea_factory_system_dashboard_v1.py | tool | MAC_A_FACTORY | not referenced in guard/entry/exec scan | EXCLUDE | No guard/entry/exec reference found; keep out of registry until explicitly bound. |
| scripts/tools/mswea_factory_system_project_guard_v1.py | tool | MAC_A_FACTORY | not referenced in guard/entry/exec scan | EXCLUDE | No guard/entry/exec reference found; keep out of registry until explicitly bound. |
| scripts/tools/mswea_factory_task_registry_sync_v1.py | tool | MAC_A_FACTORY | scripts/guards/* (rg hits in stdout) | REGISTER | Invoked by guard(s) in MAC_A flows; failure blocks guard execution. |
| scripts/tools/mswea_factory_template_pack_v1.py | tool | MAC_A_FACTORY | scripts/guards/* (rg hits in stdout) | REGISTER | Invoked by guard(s) in MAC_A flows; failure blocks guard execution. |
| scripts/tools/mswea_factory_trend_miner_v1.py | tool | MAC_A_FACTORY | scripts/guards/* (rg hits in stdout) | REGISTER | Invoked by guard(s) in MAC_A flows; failure blocks guard execution. |
| scripts/tools/mswea_git_write_fix_pack_v1.sh | tool | MAC_A_FACTORY | not referenced in guard/entry/exec scan | EXCLUDE | No guard/entry/exec reference found; keep out of registry until explicitly bound. |
| scripts/tools/mswea_gitstation_doctor_fix_v1.py | tool | MAC_A_FACTORY | scripts/guards/* (rg hits in stdout) | REGISTER | Invoked by guard(s) in MAC_A flows; failure blocks guard execution. |
| scripts/tools/mswea_gitstation_enable_rerere_v1.sh | tool | MAC_A_FACTORY | scripts/guards/* (rg hits in stdout) | REGISTER | Invoked by guard(s) in MAC_A flows; failure blocks guard execution. |
| scripts/tools/mswea_guard_manifest_validate_v1.py | tool | MAC_A_FACTORY | not referenced in guard/entry/exec scan | EXCLUDE | No guard/entry/exec reference found; keep out of registry until explicitly bound. |
| scripts/tools/mswea_guard_template_gen_v1.py | tool | MAC_A_FACTORY | not referenced in guard/entry/exec scan | EXCLUDE | No guard/entry/exec reference found; keep out of registry until explicitly bound. |
| scripts/tools/mswea_local_exclude_install_v1.py | tool | MAC_A_FACTORY | not referenced in guard/entry/exec scan | EXCLUDE | No guard/entry/exec reference found; keep out of registry until explicitly bound. |
| scripts/tools/mswea_local_exec_enqueue_v1.py | tool | MAC_A_FACTORY | not referenced in guard/entry/exec scan | EXCLUDE | No guard/entry/exec reference found; keep out of registry until explicitly bound. |
| scripts/tools/mswea_local_exec_install_launchagent_v1.py | tool | MAC_A_FACTORY | not referenced in guard/entry/exec scan | EXCLUDE | No guard/entry/exec reference found; keep out of registry until explicitly bound. |
| scripts/tools/mswea_local_exec_uninstall_launchagent_v1.py | tool | MAC_A_FACTORY | not referenced in guard/entry/exec scan | EXCLUDE | No guard/entry/exec reference found; keep out of registry until explicitly bound. |
| scripts/tools/mswea_local_exec_v1.py | tool | MAC_A_FACTORY | scripts/guards/* (rg hits in stdout) | REGISTER | Invoked by guard(s) in MAC_A flows; failure blocks guard execution. |
| scripts/tools/mswea_patch_delivery_policy_v1.py | tool | MAC_A_FACTORY | scripts/guards/* (rg hits in stdout) | REGISTER | Invoked by guard(s) in MAC_A flows; failure blocks guard execution. |
| scripts/tools/mswea_runner_v2.py | tool | MAC_A_FACTORY | scripts/guards/* (rg hits in stdout) | REGISTER | Invoked by guard(s) in MAC_A flows; failure blocks guard execution. |
| scripts/tools/mswea_status_v1.py | tool | MAC_A_FACTORY | scripts/guards/* (rg hits in stdout) | REGISTER | Invoked by guard(s) in MAC_A flows; failure blocks guard execution. |
| scripts/tools/mswea_taskmap_reconciliation_v1.py | tool | MAC_A_FACTORY | scripts/guards/* (rg hits in stdout) | REGISTER | Invoked by guard(s) in MAC_A flows; failure blocks guard execution. |
| scripts/tools/mswea_weekly_install_launchagent_v1.py | tool | MAC_A_FACTORY | not referenced in guard/entry/exec scan | EXCLUDE | No guard/entry/exec reference found; keep out of registry until explicitly bound. |
| scripts/tools/mswea_weekly_report_v1.py | tool | MAC_A_FACTORY | scripts/guards/* (rg hits in stdout) | REGISTER | Invoked by guard(s) in MAC_A flows; failure blocks guard execution. |
| scripts/tools/mswea_weekly_schedule_plan_v1.py | tool | MAC_A_FACTORY | not referenced in guard/entry/exec scan | EXCLUDE | No guard/entry/exec reference found; keep out of registry until explicitly bound. |
| scripts/tools/mswea_weekly_scheduler_v1.py | tool | MAC_A_FACTORY | not referenced in guard/entry/exec scan | EXCLUDE | No guard/entry/exec reference found; keep out of registry until explicitly bound. |
| scripts/tools/mswea_weekly_uninstall_launchagent_v1.py | tool | MAC_A_FACTORY | not referenced in guard/entry/exec scan | EXCLUDE | No guard/entry/exec reference found; keep out of registry until explicitly bound. |
| scripts/tools/ns_ux_200_language_validator_v1.py | tool | MAC_A_FACTORY | scripts/guards/* (rg hits in stdout) | REGISTER | Invoked by guard(s) in MAC_A flows; failure blocks guard execution. |
| scripts/tools/ns_ux_201_validator_v1.py | tool | MAC_A_FACTORY | scripts/guards/* (rg hits in stdout) | REGISTER | Invoked by guard(s) in MAC_A flows; failure blocks guard execution. |
| scripts/tools/ns_ux_202_validator_v1.py | tool | MAC_A_FACTORY | scripts/guards/* (rg hits in stdout) | REGISTER | Invoked by guard(s) in MAC_A flows; failure blocks guard execution. |
| scripts/tools/ns_ux_203_validator_v1.py | tool | MAC_A_FACTORY | scripts/guards/* (rg hits in stdout) | REGISTER | Invoked by guard(s) in MAC_A flows; failure blocks guard execution. |
| scripts/tools/ns_ux_204_validator_v1.py | tool | MAC_A_FACTORY | scripts/guards/* (rg hits in stdout) | REGISTER | Invoked by guard(s) in MAC_A flows; failure blocks guard execution. |
| scripts/tools/ns_ux_205_validator_v1.py | tool | MAC_A_FACTORY | scripts/guards/* (rg hits in stdout) | REGISTER | Invoked by guard(s) in MAC_A flows; failure blocks guard execution. |
| scripts/tools/ns_ux_206_validator_v1.py | tool | MAC_A_FACTORY | scripts/guards/* (rg hits in stdout) | REGISTER | Invoked by guard(s) in MAC_A flows; failure blocks guard execution. |
| scripts/tools/ns_ux_207_validator_v1.py | tool | MAC_A_FACTORY | scripts/guards/* (rg hits in stdout) | REGISTER | Invoked by guard(s) in MAC_A flows; failure blocks guard execution. |
| scripts/tools/ns_ux_208_validator_v1.py | tool | MAC_A_FACTORY | scripts/guards/* (rg hits in stdout) | REGISTER | Invoked by guard(s) in MAC_A flows; failure blocks guard execution. |
| scripts/tools/ns_ux_209_validator_v1.py | tool | MAC_A_FACTORY | scripts/guards/* (rg hits in stdout) | REGISTER | Invoked by guard(s) in MAC_A flows; failure blocks guard execution. |
| scripts/tools/ns_ux_210_validator_v1.py | tool | MAC_A_FACTORY | scripts/guards/* (rg hits in stdout) | REGISTER | Invoked by guard(s) in MAC_A flows; failure blocks guard execution. |
| scripts/tools/ns_ux_211_validator_v1.py | tool | MAC_A_FACTORY | scripts/guards/* (rg hits in stdout) | REGISTER | Invoked by guard(s) in MAC_A flows; failure blocks guard execution. |
| scripts/tools/ns_ux_212_validator_v1.py | tool | MAC_A_FACTORY | scripts/guards/* (rg hits in stdout) | REGISTER | Invoked by guard(s) in MAC_A flows; failure blocks guard execution. |
| scripts/tools/ns_ux_213_validator_v1.py | tool | MAC_A_FACTORY | scripts/guards/* (rg hits in stdout) | REGISTER | Invoked by guard(s) in MAC_A flows; failure blocks guard execution. |
| scripts/tools/ns_ux_214_validator_v1.py | tool | MAC_A_FACTORY | scripts/guards/* (rg hits in stdout) | REGISTER | Invoked by guard(s) in MAC_A flows; failure blocks guard execution. |
| scripts/tools/ns_ux_215_validator_v1.py | tool | MAC_A_FACTORY | scripts/guards/* (rg hits in stdout) | REGISTER | Invoked by guard(s) in MAC_A flows; failure blocks guard execution. |
| scripts/tools/ns_ux_216_validator_v1.py | tool | MAC_A_FACTORY | scripts/guards/* (rg hits in stdout) | REGISTER | Invoked by guard(s) in MAC_A flows; failure blocks guard execution. |
| scripts/tools/ns_ux_217_validator_v1.py | tool | MAC_A_FACTORY | scripts/guards/* (rg hits in stdout) | REGISTER | Invoked by guard(s) in MAC_A flows; failure blocks guard execution. |
| scripts/tools/ns_ux_218_validator_v1.py | tool | MAC_A_FACTORY | scripts/guards/* (rg hits in stdout) | REGISTER | Invoked by guard(s) in MAC_A flows; failure blocks guard execution. |
| scripts/tools/ns_ux_219_validator_v1.py | tool | MAC_A_FACTORY | scripts/guards/* (rg hits in stdout) | REGISTER | Invoked by guard(s) in MAC_A flows; failure blocks guard execution. |
| scripts/tools/ns_ux_220_validator_v1.py | tool | MAC_A_FACTORY | scripts/guards/* (rg hits in stdout) | REGISTER | Invoked by guard(s) in MAC_A flows; failure blocks guard execution. |
| scripts/tools/ns_ux_221_validator_v1.py | tool | MAC_A_FACTORY | scripts/guards/* (rg hits in stdout) | REGISTER | Invoked by guard(s) in MAC_A flows; failure blocks guard execution. |
| scripts/tools/ns_ux_222_validator_v1.py | tool | MAC_A_FACTORY | scripts/guards/* (rg hits in stdout) | REGISTER | Invoked by guard(s) in MAC_A flows; failure blocks guard execution. |
| scripts/tools/ns_ux_223_validator_v1.py | tool | MAC_A_FACTORY | scripts/guards/* (rg hits in stdout) | REGISTER | Invoked by guard(s) in MAC_A flows; failure blocks guard execution. |
| scripts/tools/ns_ux_224_validator_v1.py | tool | MAC_A_FACTORY | scripts/guards/* (rg hits in stdout) | REGISTER | Invoked by guard(s) in MAC_A flows; failure blocks guard execution. |
| scripts/tools/ns_ux_225_validator_v1.py | tool | MAC_A_FACTORY | scripts/guards/* (rg hits in stdout) | REGISTER | Invoked by guard(s) in MAC_A flows; failure blocks guard execution. |
| scripts/tools/ns_ux_226_validator_v1.py | tool | MAC_A_FACTORY | scripts/guards/* (rg hits in stdout) | REGISTER | Invoked by guard(s) in MAC_A flows; failure blocks guard execution. |
| scripts/tools/ns_ux_227_validator_v1.py | tool | MAC_A_FACTORY | scripts/guards/* (rg hits in stdout) | REGISTER | Invoked by guard(s) in MAC_A flows; failure blocks guard execution. |
| scripts/tools/ns_ux_228_validator_v1.py | tool | MAC_A_FACTORY | scripts/guards/* (rg hits in stdout) | REGISTER | Invoked by guard(s) in MAC_A flows; failure blocks guard execution. |
| scripts/tools/ns_ux_229_validator_v1.py | tool | MAC_A_FACTORY | scripts/guards/* (rg hits in stdout) | REGISTER | Invoked by guard(s) in MAC_A flows; failure blocks guard execution. |
| scripts/tools/ns_ux_230_validator_v1.py | tool | MAC_A_FACTORY | scripts/guards/* (rg hits in stdout) | REGISTER | Invoked by guard(s) in MAC_A flows; failure blocks guard execution. |
| scripts/tools/ns_ux_231_validator_v1.py | tool | MAC_A_FACTORY | scripts/guards/* (rg hits in stdout) | REGISTER | Invoked by guard(s) in MAC_A flows; failure blocks guard execution. |
| scripts/tools/ns_ux_232_validator_v1.py | tool | MAC_A_FACTORY | scripts/guards/* (rg hits in stdout) | REGISTER | Invoked by guard(s) in MAC_A flows; failure blocks guard execution. |
| scripts/tools/ns_ux_233_validator_v1.py | tool | MAC_A_FACTORY | scripts/guards/* (rg hits in stdout) | REGISTER | Invoked by guard(s) in MAC_A flows; failure blocks guard execution. |
| scripts/tools/ns_ux_234_validator_v1.py | tool | MAC_A_FACTORY | scripts/guards/* (rg hits in stdout) | REGISTER | Invoked by guard(s) in MAC_A flows; failure blocks guard execution. |
| scripts/tools/ns_ux_235_validator_v1.py | tool | MAC_A_FACTORY | scripts/guards/* (rg hits in stdout) | REGISTER | Invoked by guard(s) in MAC_A flows; failure blocks guard execution. |
| scripts/tools/ns_ux_236_validator_v1.py | tool | MAC_A_FACTORY | scripts/guards/* (rg hits in stdout) | REGISTER | Invoked by guard(s) in MAC_A flows; failure blocks guard execution. |
| scripts/tools/ns_ux_237_validator_v1.py | tool | MAC_A_FACTORY | scripts/guards/* (rg hits in stdout) | REGISTER | Invoked by guard(s) in MAC_A flows; failure blocks guard execution. |
| scripts/tools/ns_ux_238_validator_v1.py | tool | MAC_A_FACTORY | scripts/guards/* (rg hits in stdout) | REGISTER | Invoked by guard(s) in MAC_A flows; failure blocks guard execution. |
| scripts/tools/ns_ux_239_validator_v1.py | tool | MAC_A_FACTORY | scripts/guards/* (rg hits in stdout) | REGISTER | Invoked by guard(s) in MAC_A flows; failure blocks guard execution. |
| scripts/tools/p4_policy_pack_normalize_v1.py | tool | MAC_A_FACTORY | not referenced in guard/entry/exec scan | EXCLUDE | No guard/entry/exec reference found; keep out of registry until explicitly bound. |
| scripts/tools/plane_writeback_v1.py | tool | MAC_A_FACTORY | n/a | EXCLUDE | Plane writeback/remote execution tool; MAC_B-only path excluded from MAC_A registry. |
| scripts/tools/read_latest_p2_validator_v1.py | tool | MAC_A_FACTORY | scripts/guards/* (rg hits in stdout) | REGISTER | Invoked by guard(s) in MAC_A flows; failure blocks guard execution. |
| scripts/tools/read_latest_p3_validator_v1.py | tool | MAC_A_FACTORY | scripts/guards/* (rg hits in stdout) | REGISTER | Invoked by guard(s) in MAC_A flows; failure blocks guard execution. |
| scripts/tools/read_latest_p3_validator_vrules_v1.py | tool | MAC_A_FACTORY | scripts/guards/* (rg hits in stdout) | REGISTER | Invoked by guard(s) in MAC_A flows; failure blocks guard execution. |
| scripts/tools/read_latest_p3_vrules_guard_v1.py | tool | MAC_A_FACTORY | scripts/guards/* (rg hits in stdout) | REGISTER | Invoked by guard(s) in MAC_A flows; failure blocks guard execution. |
| scripts/tools/sealed_result_payload_v1.py | tool | MAC_A_FACTORY | not referenced in guard/entry/exec scan | EXCLUDE | No guard/entry/exec reference found; keep out of registry until explicitly bound. |
| scripts/tools/tag_to_module_mapping_validator_v1.py | tool | MAC_A_FACTORY | scripts/guards/* (rg hits in stdout) | REGISTER | Invoked by guard(s) in MAC_A flows; failure blocks guard execution. |
| scripts/guards/_lib/exec_bit_policy.sh | adapter | MAC_A_FACTORY | scripts/guards/* (sourced) | EXCLUDE | Guard library sourced by other scripts; not a standalone entrypoint. |
| scripts/tools/__pycache__/mswea_factory_seal_pipeline_entry_alias_v1.cpython-311.pyc | adapter | MAC_A_FACTORY | n/a | EXCLUDE | Exec/entry name match but not an entrypoint; exclude from registry. |

## Explicit Exclusions
- `scripts/tools/plane_writeback_v1.py` is a remote/Plane writeback tool and is MAC_B-only; keep out of MAC_A registry scope.
- `scripts/tools/__init__.py` and `scripts/tools/.DS_Store` are non-executable artifacts and must never be registered.
- `scripts/guards/_lib/exec_bit_policy.sh` is a sourced helper, not an entrypoint.
- Non-executable templates or docs (e.g., `scripts/tools/mswea_factory_hooks_templates_v1/*`, `docs/**`, `prompts/**`, `archive/**`) are out of scope for mechanization registry.

## Governance Conclusions
- MAC_A registry scope is limited to guard entrypoint scripts (`scripts/guards/*.sh`) and tool executables that are directly invoked by guards or dedicated entry/exec flows.
- Tools without a direct guard/entry/exec reference remain excluded until a governance binding explicitly introduces them.
- MAC_B/Plane/remote writeback paths are explicitly excluded to keep MAC_A execution semantics isolated.
