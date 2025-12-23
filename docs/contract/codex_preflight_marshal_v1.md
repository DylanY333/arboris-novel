# Codex Preflight Marshal v1 (Contract)

Goal:
- Prevent "rabbit-hole" loops by stopping before Codex edits any file.
- Enforce clean workspace, file-level scope, SSOT rg-hittable, and declared test command.

Rule:
- For any non-STOP submission, the task MUST be preceded by a PASS run of:
  scripts/gates/codex_preflight_marshal_v1.sh

Rollback rule:
- If preflight fails, do NOT start Codex edits.
- Fix workspace/SSOT/scope at the proper upstream layer (Architect or human hygiene).

Example (impl task):
bash scripts/gates/codex_preflight_marshal_v1.sh \
  --taskid NS-PE-910-Impl-SnapshotRenderer-v1 \
  --type impl \
  --allowed backend/app/services/prompt_engine/e2e_render_snapshot_v1.py,backend/tests/prompt_engine/test_e2e_render_snapshot_v1.py,scripts/guards/ns_pe_910_impl_snapshotrenderer_v1_run_all.sh \
  --deps openspec/specs/prompt_engine/pe_e2e_dependencies_v1.md,docs/module_maps/module6_promptengine_canonical_paths_v1.md \
  --need-rg 'LLM_INVOKE_MODE:\s*SNAPSHOT_ONLY@openspec/specs/prompt_engine/pe_e2e_dependencies_v1.md','\bllm_invoke\b@docs/module_maps/module6_promptengine_canonical_paths_v1.md' \
  --pytest 'pytest -q -o addopts= backend/tests/prompt_engine/test_e2e_render_snapshot_v1.py'
