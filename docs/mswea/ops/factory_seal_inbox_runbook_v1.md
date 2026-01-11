# Factory Seal Inbox v1 Runbook

Purpose:
- Validate and queue seal requests from decision_inbox.

Command:
```bash
python3 scripts/tools/mswea_factory_seal_inbox_v1.py --factory-root "/absolute/factory"
```

Directories:
- decision_inbox/seal_requests
- decision_inbox/seal_queue
- decision_inbox/seal_done
- decision_inbox/seal_rejected

Logs:
- dashboards/seal_inbox_v1.jsonl
- artifacts/audit/seal_inbox_audit_v1.jsonl
