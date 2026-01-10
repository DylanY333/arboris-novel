# MSWEA Factory Retention Policy v1

## Permanent Keep (Do Not Delete)
- `artifacts/**/mswea/roadmap/**` (ledger + snapshot)
- `artifacts/**/mswea/local_exec/audit_v1.jsonl`
- `artifacts/**/mswea/weekly/**`

## Rolling Retention (Default 90 Days)
- `artifacts/**/mswea/local_exec/inbox/**`
- `artifacts/**/mswea/local_exec/applied/**`
- `artifacts/**/mswea/local_exec/failed/**`

## Execution
- Default mode is print-only (no deletions).
- Set `APPLY=1` to delete candidates.
- Reports are written to:
  - `dashboards/janitor_report_v1.md`
  - `dashboards/janitor_report_v1.json`
