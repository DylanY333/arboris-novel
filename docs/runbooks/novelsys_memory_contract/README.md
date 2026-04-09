# Novel System Construction Memory Contract (v1)

This folder is the memory-first construction contract for the approved P0 roadmap.

## Files

- `construction_charter_v1.json`: immutable charter for this wave; do not overwrite in place, bump version instead.
- `decision_log_v1.jsonl`: append-only decisions; one line per JSON record.
- `openmemory_status_v1.json`: latest OpenMemory health marker used by drift check.
- `evidence/`: command outputs and validation artifacts referenced by decisions.

## Drift check

```bash
cd /Users/dylanyeh/Dev/Projects/arboris-novel-v1.1.0-enhanced
python3 scripts/tools/drift_check_v1.py \
  --charter docs/runbooks/novelsys_memory_contract/construction_charter_v1.json \
  --decision-log docs/runbooks/novelsys_memory_contract/decision_log_v1.jsonl \
  --openmemory-status docs/runbooks/novelsys_memory_contract/openmemory_status_v1.json \
  --out-json docs/runbooks/novelsys_memory_contract/evidence/drift_check_v1_report.json
```

Fail-closed condition is `BLOCKED:memory_drift_detected`.
