# Seal Request Consumer Entry Runbook v1

## Purpose
Freeze the single canonical entry that consumes seal request ready.json files.

## Canonical Entry (唯一入口)
- `scripts/tools/mswea_factory_seal_gate_orchestrator_v1.py`

## Inputs
- `<FACTORY_ROOT>/decision_inbox/seal_requests/*.ready.json`

## Outputs
- `<FACTORY_ROOT>/decision_inbox/seal_queue/<request_id>.json`
- `<FACTORY_ROOT>/decision_inbox/seal_state/<request_id>.json`
- `<FACTORY_ROOT>/artifacts/audit/seal_gate_v1.jsonl`
- `<FACTORY_ROOT>/dashboards/seal_gate_v1.json`
- `<FACTORY_ROOT>/dashboards/seal_gate_v1.md`

## Command
```bash
python3 scripts/tools/mswea_factory_seal_gate_orchestrator_v1.py \
  --factory-root "<FACTORY_ROOT>"
```

## Notes
- No other consumer entry is valid.
- Any reference to the deprecated seal request consumer v1 script is forbidden.
