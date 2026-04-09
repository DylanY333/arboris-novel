# GitNexus Runtime Core Probe Report v1

## Scope
- source repo: `/Users/dylanyeh/Dev/Projects/arboris-novel-v1.1.0-enhanced`
- mirror repo: `~/.cache/gitnexus-mirrors/arboris-novel-v1.1.0-enhanced-runtime-core-mirror`
- profile: `runtime-core`

## Index Stats
- files: `706`
- nodes: `4147`
- edges: `10302`
- communities: `475`
- processes: `300`
- indexed commit: `fa33042`

## Probe Verdict
- `runtime-core` is clean enough to act as the default architecture-navigation substrate for module discovery.
- `artifacts/.../repo/...` pollution is absent in the verified probe results.
- `scripts/tools/*` no longer dominate broad concept search results.
- GitNexus MCP inside the current Codex session still does not see the repo; verification in this report is CLI-based.

## Probes
### StoryEngine
- concept query: `story engine`
- top runtime paths:
  - `backend/app/services/story_rag_service.py`
  - `backend/app/services/story_engine_service.py`
  - `backend/app/services/story_engine/context_inspector_service.py`
  - `backend/app/services/story_engine/payload_builder.py`
  - `backend/app/services/story_engine/context_merge_service.py`
- symbol query: `StoryEngineService`
  - resolved file: `backend/app/services/story_engine_service.py`
- context query: `StoryEngineService`
  - incoming router: `backend/app/api/routers/story_engine.py`

### ContextInspector
- context query: `ContextInspectorService`
  - resolved file: `backend/app/services/story_engine/context_inspector_service.py`
  - incoming router: `backend/app/api/routers/story_debug.py`

### Worldbook
- concept query: `worldbook`
- matched runtime paths:
  - `backend/app/api/routers/worldbook_engine.py`
  - `backend/app/services/rag_engine_service.py`

### PromptEngine
- concept query: `prompt engine`
- matched runtime paths:
  - `backend/app/services/prompt_service.py`
  - `backend/app/repositories/prompt_repository.py`

### WritingDesk
- concept query: `WritingDesk`
- matched runtime paths:
  - `backend/app/services/writingdesk/minimal_view_v1.py`
  - `frontend/src/stores/novel.ts`

### OpenClaw
- concept query: `OpenClaw`
- matched runtime paths:
  - `backend/app/services/openclaw_assistant_service.py`
  - `backend/app/api/routers/openclaw_assistant.py`
  - `frontend/src/api/openclawAssistant.ts`

## Limitations
- wrapper support for `query/context/impact` is newly added but still unverified in this report; the probe commands that produced these findings used the raw GitNexus binary.
- `impact` output for `StoryEngineService` remained sparse; blast-radius analysis should not yet be treated as complete proof of dependency coverage.
- `runtime-with-tools` remains useful for tool-chain discovery but should not be the default architecture index.
