# Novel System Repository Tree v1 (macA)

```mermaid
graph TD
  R["/Users/dylanyeh/Dev/Projects/arboris-novel-v1.1.0-enhanced"] --> B["backend/app/services"]
  R --> F["frontend/src"]
  R --> O["openspec/specs"]
  R --> D["docs/{module_maps,taskmaps,prd}"]
  R --> S["scripts/{gates,guards,tools,runner}"]
  R --> K["knowledge_hot_core"]
  R --> TR["task_registry"]

  B --> B1["advice/evaluator/ingest/prompt_engine/rag/story_engine/worldbook/writingdesk"]
  F --> F1["views/WritingDesk.vue + writing-desk components + stores + api"]
  O --> O1["rag/workflow/prompt_engine/story_engine/eval/worldbook/system"]
  D --> D1["docs/prd/openclaw/PRD_v1.md + taskmap_openclaw_novel_system_v2.*"]
```

## Runtime Ownership
- macA: execution runtime + source implementation.
- macB: orchestration, evidence indexing, Plane governance.
