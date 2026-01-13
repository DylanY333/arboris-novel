# Factory Make Patch + Ready Runbook v3

## Purpose
Generate a format-patch and ready.json with a single orchestrator entry.

## Command
```
python3 scripts/tools/mswea_factory_make_patch_and_ready_v3.py \
  --task-id FACTORY-075-IMPL-001 \
  --factory-root /Users/dylanyeh/Dev/MSWEA-Factory \
  --commit-message "Describe changes" \
  --guards ./scripts/guards/mswea_gov_preflight_entry_v1_run_all.sh \
  --guards ./scripts/guards/mswea_factory_075_impl_001_v1_run_all.sh \
  --add-files scripts/tools/mswea_factory_make_patch_and_ready_v3.py \
  --no-dry-run
```

## Outputs
- <FACTORY_ROOT>/artifacts/patches/<TASK_ID>/<TASK_ID>.format.patch
- <FACTORY_ROOT>/decision_inbox/seal_requests/<TASK_ID>.ready.json
- Stdout includes: DRY_RUN=1|0

## Notes
- Default is DRY_RUN (no files written). Use `--no-dry-run` to write outputs.
