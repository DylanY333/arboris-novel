# MSWEA Factory Decision Inbox Runbook v1

## Purpose
Generate a deterministic human decision inbox from factory status and artifacts.

## Command
```bash
python3 scripts/tools/mswea_factory_decision_inbox_v1.py --factory-root "$HOME/Dev/MSWEA-Factory"
```

## Outputs
- `dashboards/decision_inbox_v1.md`
- `dashboards/decision_inbox_v1.json`

## Summary Key Lines
- `DECISIONS_TOTAL`
- `DECISIONS_BLOCKED`
- `DECISIONS_FAIL`
- `DECISIONS_POLICY_REQUIRED`

## Notes
- Items are sorted by severity (POLICY_REQUIRED > FAIL > BLOCKED), then project_id.
- Evidence refs always point to paths under the factory root.
