# Agent Output Inbox v1 Runbook

Purpose:
- Provide a staging inbox for Agent outputs.

Enqueue example:
```bash
python3 scripts/tools/mswea_agent_inbox_enqueue_v1.py \
  --factory-root "/absolute/factory" \
  --task-id "FACTORY-021" \
  --source "codex" \
  --payload-text "descriptor payload"
```

List example:
```bash
python3 scripts/tools/mswea_agent_inbox_list_v1.py \
  --factory-root "/absolute/factory"
```

Notes:
- Inbox stores metadata JSON and payload files under artifacts.
- No execution is triggered by inbox operations.
