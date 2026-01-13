# Factory Builder Entry Gate Runbook v1

## Purpose
Ensure every Builder/Factory run passes the clean gate before any work starts.

## Command
```
./scripts/guards/mswea_factory_073_builder_entry_gate_v1_run_all.sh
```

## Behavior
- Delegates to the Builder Clean Gate (072).
- Acts as a blocking entry gate only.

## Stdout Keys
- TASK_ID
- POLICY_FACTORY_073_IMPL_001
- BLOCK_REASON
- exit
