# Factory Make Patch + Ready Runbook v2

## Purpose
Generate a format-patch and ready.json deterministically for Factory sealing.

## Command
```
python3 scripts/tools/mswea_factory_make_patch_and_ready_v2.py \
  --task-id FACTORY-050-IMPL-001 \
  --factory-root /Users/dylanyeh/Dev/MSWEA-Factory \
  --commit-message "Describe changes" \
  --guards ./scripts/guards/mswea_gov_preflight_entry_v1_run_all.sh \
  --guards ./scripts/guards/mswea_factory_050_impl_001_v1_run_all.sh \
  --add-files scripts/tools/mswea_factory_make_patch_and_ready_v2.py
```

## Outputs
- /Users/dylanyeh/Dev/MSWEA-Factory/artifacts/patches/<TASK_ID>/<TASK_ID>.format.patch
- /Users/dylanyeh/Dev/MSWEA-Factory/decision_inbox/seal_requests/<TASK_ID>.ready.json
