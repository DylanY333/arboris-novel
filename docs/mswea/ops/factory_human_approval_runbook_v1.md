# Factory Human Approval Runbook v1

Purpose:
- Render approval packets and allow humans to approve/reject/defer.

Render example:
```bash
python3 scripts/tools/mswea_factory_approval_packet_render_v1.py \
  --factory-root "/absolute/factory" \
  --task-id "FACTORY-025" \
  --descriptor-id "desc-1" \
  --risk-level "low" \
  --summary "Review descriptor"
```

Read example:
```bash
python3 scripts/tools/mswea_factory_approval_packet_read_v1.py \
  --packet "/absolute/factory/dashboards/approvals/FACTORY-025-desc-1.json"
```

Notes:
- Humans should only change status and reason fields.
