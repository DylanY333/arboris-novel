# Factory Guard Exec-Bit Apply Runbook v1

## Purpose
Apply exec-bit to task-scoped factory guard scripts without glob chmod.

## Dry Run (default)
```
python3 scripts/tools/mswea_factory_guard_execbit_apply_v1.py \
  scripts/guards/mswea_factory_074_impl_001_v1_run_all.sh
```

## Apply Mode
```
python3 scripts/tools/mswea_factory_guard_execbit_apply_v1.py \
  --apply scripts/guards/mswea_factory_074_impl_001_v1_run_all.sh
```

## Outputs
- RESULT=PASS|FAIL
- REASON_CODE=OK|GLOB_NOT_ALLOWED|NON_FACTORY_GUARD|PATH_MISSING
- DRY_RUN=1|0
- UPDATED_COUNT=<int>
