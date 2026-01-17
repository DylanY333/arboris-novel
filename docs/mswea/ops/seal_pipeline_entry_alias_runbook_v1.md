# Seal Pipeline Entry Alias Runbook v1

## Purpose
Freeze the single canonical entry for Seal pipeline execution via an alias/router.

## Canonical Entry (ONLY)
- `scripts/tools/mswea_factory_seal_pipeline_entry_alias_v1.py`

## Delegate Target (Read-Only)
- `scripts/tools/mswea_factory_seal_gate_orchestrator_v1.py`

## Invocation
```bash
python3 scripts/tools/mswea_factory_seal_pipeline_entry_alias_v1.py --factory-root "/absolute/factory"
```

## Forbidden Paths
- Direct execution of `scripts/tools/mswea_factory_seal_gate_orchestrator_v1.py` is prohibited.
- Any reference to the legacy seal request consumer v1 script is forbidden.

## Guard
- `./scripts/guards/factory_seal_pipeline_entry_alias_v1_run_all.sh`
