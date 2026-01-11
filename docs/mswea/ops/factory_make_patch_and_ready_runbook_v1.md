# Factory Make Patch + Ready Runbook v1

## Purpose
Generate a cached patch and ready.json for Factory sealing without committing or merging.

## Dry Run (default)
```
python3 scripts/tools/mswea_factory_make_patch_and_ready_v1.py \
  --task-id FACTORY-049-IMPL-001 \
  --factory-root /Users/dylanyeh/Dev/MSWEA-Factory \
  --commit-message "Describe changes" \
  --guards ./scripts/guards/mswea_gov_preflight_entry_v1_run_all.sh \
  --guards ./scripts/guards/mswea_factory_049_impl_001_v1_run_all.sh \
  --add-files scripts/tools/mswea_factory_make_patch_and_ready_v1.py
```

## Patch Generation Steps (scripted)
1) git add <add-files>
2) git --no-pager diff --cached -U20
3) git reset

## Outputs
- <FACTORY_ROOT>/artifacts/patches/<TASK_ID>/<TASK_ID>.cached.patch
- <FACTORY_ROOT>/decision_inbox/seal_requests/<TASK_ID>.ready.json
