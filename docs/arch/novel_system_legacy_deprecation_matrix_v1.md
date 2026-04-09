# Novel System Legacy Deprecation Matrix v1

| legacy_item | disposition | replacement_source | removal_condition |
| --- | --- | --- | --- |
| `docs/taskmaps/taskmap_openclaw_novel_system_v2.md` | legacy input | `docs/taskmaps/novel_system_expanded_taskmap_v1.md` | All readers and task routing references migrate to the expanded taskmap and no workflow links point to the v2 taskmap. |
| `docs/taskmaps/taskmap_openclaw_novel_system_v2.json` | legacy input | `docs/taskmaps/novel_system_expanded_taskmap_v1.json` | All programmatic task navigation consumes the expanded taskmap instead of the v2 JSON payload. |
| `/Users/dylanyeh/bin/oc_dispatch_codex_job_v4.sh` | retained for compatibility | `/Users/dylanyeh/mswea_runner_surface/plane_tools/auto_exec_entrypoint_v1.sh` | No governed Novel System flow invokes the old dual-mac dispatch path. |
| `docs/module_maps/*` | non-authoritative historical input | `docs/arch/novel_system_architecture_atlas_v1.md + docs/ssot/novel_system_module_code_prompt_map_v1.json` | All locator, registry, and guard consumers stop requiring module_maps as canonical dependencies. |
| `scripts/release/append_module*_snapshot.sh` | archive candidate | `docs/arch/novel_system_legacy_deprecation_matrix_v1.md and direct registry/atlas references` | No release or audit workflow needs snapshot appends into docs/module_maps. |
| `scripts/guards/* using docs/module_maps/* as hard deps` | retained for compatibility | `docs/ssot/novel_system_module_registry_v4.json + scripts/tools/ns_module_locator_v1.py` | Guard scripts are rewired to registry/locator or retired entirely. |
| `backend/prompts/220个/*` | reference only | `docs/ssot/novel_system_runtime_prompt_locator_v1.json` | A future promotion explicitly lifts individual assets into runtime canonical prompt ownership. |
| `plane_import/audit/v3/* as product architecture reading layer` | evidence only | `docs/arch/novel_system_architecture_atlas_v1.md + docs/taskmaps/novel_system_expanded_taskmap_v1.md` | Main repo docs answer module/code/prompt/task navigation without evidence browsing. |
