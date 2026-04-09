# GitNexus Runtime Mirror Strategy v1

## Why This Exists
- Direct canonical indexing proved that GitNexus 1.4.1 can index the Novel System repo.
- It also proved that direct canonical indexing is too noisy for broad architecture discovery because generated paths under `artifacts/.../repo/...` leak into concept queries.
- It further showed that a naive filtered mirror that still includes `scripts/**` lets tooling and governance helpers dominate broad concept queries.
- That means direct canonical indexing is valid for status and targeted symbol lookups, but not yet a clean architecture-navigation substrate.

## Strategy
- Build a curated runtime-only mirror on macA.
- Index the mirror with GitNexus instead of relying on the full canonical working tree for broad concept search.
- Keep the canonical repo as the authority source.
- Treat the mirror as a read-only navigation/index substrate.
- Split mirror profiles by navigation intent instead of forcing one mixed index:
  - `runtime-core`: default architecture-navigation substrate
  - `runtime-with-tools`: broader operational/debug substrate that keeps `scripts/**`

## Mirror Profiles
### `runtime-core`
- includes:
  - `backend/app/**`
  - `backend/prompts/**`
  - `frontend/src/**`
  - `task_registry/**`
  - root project metadata files needed to keep the mirror legible
- excludes:
  - `scripts/**`
  - `artifacts/**`
  - tests
  - generated evidence and release outputs
  - docs
  - local runtime caches and environments

### `runtime-with-tools`
- includes:
  - everything from `runtime-core`
  - `scripts/**`
- intended use:
  - operational tracing
  - tool-chain debugging
  - governance/helper script discovery

## Verified Results
### `runtime-with-tools`
- mirror repo: `~/.cache/gitnexus-mirrors/arboris-novel-v1.1.0-enhanced-runtime-with-tools-mirror`
- indexed successfully on macA via `gitnexus_runtime_mirror_index_v1.sh --profile runtime-with-tools`
- query probe no longer returned `artifacts/.../repo/...` paths
- downside: broad concept probes such as `story engine` still surfaced `scripts/tools/*` definitions/processes high in the results

### `runtime-core`
- mirror repo: `~/.cache/gitnexus-mirrors/arboris-novel-v1.1.0-enhanced-runtime-core-mirror`
- intended default for architecture navigation
- indexed successfully on macA via `gitnexus_runtime_mirror_index_v1.sh --profile runtime-core`
- observed stats:
  - `706 files`
  - `4147 nodes`
  - `10302 edges`
  - `475 clusters`
  - `300 flows`
- broad `story engine` probe no longer surfaced `artifacts/.../repo/...` or `scripts/tools/*` in top results
- verified symbol/flow probes:
  - `StoryEngineService` -> `backend/app/services/story_engine_service.py`
  - incoming router -> `backend/app/api/routers/story_engine.py`
  - `ContextInspectorService` -> `backend/app/services/story_engine/context_inspector_service.py`
  - incoming router -> `backend/app/api/routers/story_debug.py`
- verified cross-module concept probes:
  - `worldbook` -> `backend/app/api/routers/worldbook_engine.py`, `backend/app/services/rag_engine_service.py`
  - `prompt engine` -> `backend/app/services/prompt_service.py`, `backend/app/repositories/prompt_repository.py`
  - `WritingDesk` -> `backend/app/services/writingdesk/*`, `frontend/src/stores/novel.ts`
  - `OpenClaw` -> `backend/app/services/openclaw_assistant_service.py`, `backend/app/api/routers/openclaw_assistant.py`, `frontend/src/api/openclawAssistant.ts`

## Entrypoint
- `scripts/tools/gitnexus_runtime_mirror_index_v1.sh`
- default:
  - `scripts/tools/gitnexus_runtime_mirror_index_v1.sh --profile runtime-core /Users/dylanyeh/Dev/Projects/arboris-novel-v1.1.0-enhanced`

## Success Criteria
1. mirror repo is generated under `~/.cache/gitnexus-mirrors/<repo>-<profile>-mirror`
2. mirror repo is a valid git repository
3. GitNexus index exists for the mirror repo
4. broad probe queries no longer return `artifacts/.../repo/...` paths in the top results
5. `runtime-core` broad probes prefer core runtime services/routes over `scripts/tools/*`
6. canonical repo remains the source of truth; mirror is explicitly secondary

## Known Limitations
- Codex session MCP still reports `No indexed repositories`; the local CLI registry and the in-session MCP registry are not yet synchronized.
- The enablement wrapper currently supports `bootstrap/analyze/status/list/clean`; `query/context/impact` still require calling the raw GitNexus binary.
- `runtime-with-tools` is useful but not clean enough to be the default architecture substrate.
