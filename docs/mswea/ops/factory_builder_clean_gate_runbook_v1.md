# Factory Builder Clean Gate Runbook v1

## Command

```
./scripts/guards/mswea_factory_072_builder_clean_gate_v1_run_all.sh
```

## Blocking Conditions

- TMP_FACTORY_PRESENT: repo root has .tmp_factory_*
- ARTIFACTS_TMP_NOT_EMPTY: artifacts/tmp exists and is not empty
- GIT_STATUS_DIRTY: tracked files have changes

## Stdout Keys

- TASK_ID
- POLICY_FACTORY_072_GOV_001
- BLOCK_REASON
- exit
