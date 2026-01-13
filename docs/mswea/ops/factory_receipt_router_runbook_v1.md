# Factory Receipt Router Runbook v1

## Purpose
Route receipts only on failure while keeping success noise low.

## Success (dashboards only)
```
python3 scripts/tools/mswea_factory_receipt_router_v1.py \
  --factory-root /Users/dylanyeh/Dev/MSWEA-Factory \
  --task-id FACTORY-076-IMPL-001 \
  --status success
```

## Fail (receipt required)
```
python3 scripts/tools/mswea_factory_receipt_router_v1.py \
  --factory-root /Users/dylanyeh/Dev/MSWEA-Factory \
  --task-id FACTORY-076-IMPL-001 \
  --status fail \
  --reason-code GUARD_FAIL
```

## Outputs
- Success: dashboards/receipt_router_v1.jsonl (optional)
- Fail: decision_outbox/receipts/<id>.receipt.json
