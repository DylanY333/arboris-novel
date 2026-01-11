# Factory Seal Gate Orchestrator v1

This runbook describes the seal gate orchestrator that evaluates seal requests
against governance conditions before queueing for execution.

## What it does

- Reads `decision_inbox/seal_requests/*.ready.json`
- Evaluates:
  - preflight guards
  - apply window status
  - approval packet status
  - idempotency (done/queued)
- Writes canonical state:
  - `decision_inbox/seal_state/<request_id>.json`
- Writes audit and dashboards:
  - `artifacts/audit/seal_gate_v1.jsonl`
  - `dashboards/seal_gate_v1.json`
  - `dashboards/seal_gate_v1.md`

## States

- `WAIT`: gate not satisfied; includes `next_check_at`
- `READY`: eligible; queued for execution
- `REJECT`: explicitly rejected (approval=false or invalid schema)
- `DONE`: already sealed, no further action

## Paths

- Requests: `<FACTORY_ROOT>/decision_inbox/seal_requests/`
- Queue: `<FACTORY_ROOT>/decision_inbox/seal_queue/`
- Done: `<FACTORY_ROOT>/decision_inbox/seal_done/`
- Rejected: `<FACTORY_ROOT>/decision_inbox/seal_rejected/`
- State: `<FACTORY_ROOT>/decision_inbox/seal_state/`
- Audit: `<FACTORY_ROOT>/artifacts/audit/seal_gate_v1.jsonl`
- Dashboards: `<FACTORY_ROOT>/dashboards/seal_gate_v1.md` and `.json`

## Apply window

The gate reads `<FACTORY_ROOT>/dashboards/apply_window_plan_v2.json` and requires:
- `apply_window == "1"`
- `status` in `READY` or `RAN`
- `stations_targeted` includes the request's `git_station_root`

If missing or closed, the request is set to `WAIT`.

## Approval packets

Approval packets are read from `<FACTORY_ROOT>/dashboards/approvals/`.
The gate looks for `<request_id>.json` or any JSON with `approval_id == request_id`.

- `approve: true` or `status=APPROVED` → approved
- `approve: false` or `status=REJECTED` → rejected
- missing or deferred → wait

## Command (manual run)

```
python3 scripts/tools/mswea_factory_seal_gate_orchestrator_v1.py \
  --factory-root "<FACTORY_ROOT>"
```
