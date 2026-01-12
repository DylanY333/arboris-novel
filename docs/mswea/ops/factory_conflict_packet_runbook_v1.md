# Factory Conflict Packet Runbook v1

## Purpose
Create deterministic decision packets for non-recoverable conflicts.

## Command
```
python3 scripts/tools/mswea_factory_conflict_packet_v1.py \
  --factory-root /Users/dylanyeh/Dev/MSWEA-Factory \
  --request-id REQ-1 \
  --reason-code merge_conflict \
  --patch-path /path/to/patch.format.patch \
  --conflict-file file_a.txt \
  --suggested-action MANUAL
```

## Outputs
- <FACTORY_ROOT>/decision_inbox/conflicts/<REQUEST_ID>/conflict_packet.json
- <FACTORY_ROOT>/decision_inbox/conflicts/<REQUEST_ID>/patch_content.patch
