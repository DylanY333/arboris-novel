## Context
- The canonical product repo exists only on macA at `/Users/dylanyeh/Dev/Projects/arboris-novel-v1.1.0-enhanced`.
- The repo already contains real bounded code clusters such as:
  - `backend/app/services/rag`
  - `backend/app/services/story_engine`
  - `backend/app/services/worldbook`
  - `backend/app/services/prompt_engine`
  - `frontend/src/views/*`
- At the same time, architecture understanding is split across:
  - runtime code trees
  - `docs/module_maps/*`
  - `backend/prompts/*` plus `backend/prompts/220个/*`
  - `task_registry/*`
  - `artifacts/*` governance/review outputs

## Goals
- Make module ownership and navigation machine-checkable.
- Make prompt ownership and runtime consumption discoverable without grep archaeology.
- Separate runtime architecture from governance/generated artifact clutter.
- Create a migration path that can be applied to the current repo and later extracted as a reusable project skeleton.

## Non-Goals
- No one-shot repo-wide file move.
- No current release/cutover mutation in this change.
- No claim that GitNexus is already enabled.

## Decisions
### 1. Five bounded contexts are the top-level architecture contract
- `Data & Knowledge`
- `Composition Engine`
- `Author Experience`
- `Governance & Release Truth`
- `Platform & Runtime`

Every runtime path, prompt asset, contract, UI surface, and test must be attributable to one of these contexts.

### 2. Module registry becomes the shared navigation surface
- The registry is the new SSOT for module lookup.
- Existing runner-era module maps remain useful, but only as historical inputs feeding the registry.
- The registry must cover runtime code, prompt assets, UI surfaces, contracts, tests, and dependency edges.

### 3. Prompts are not one pool
- `backend/prompts/*.md` is the current runtime prompt surface.
- `backend/prompts/220个/*` is treated as reference-only prompt library content unless explicitly promoted.
- manifest/review/overlay/release prompt artifacts are governance assets, not runtime prompt files.

### 4. Missing overlay files are first-class architecture gaps
- `task_registry/novel_engine_registry_v1.json` references `prompt_overlays/*.json`.
- No matching overlay files were found in the canonical repo during baseline inspection.
- These refs must be tracked as unresolved inventory gaps until real runtime assets exist or the registry is corrected.

### 5. GitNexus is required, but not yet a baseline dependency
- Current state:
  - MCP: `repos: []`
  - macA: `gitnexus` binary missing
- Therefore GitNexus must be treated as a prerequisite work item for architecture truth enrichment, not as an existing source of truth.

### 6. Migration is phased only
- Phase 0: inventory, registry, classification, enablement decision, ADR
- Phase 1: boundary freeze and ownership mapping
- Phase 2: facades/adapters and compatibility layer
- Phase 3: physical path cleanup and future-project skeleton extraction

## Risks / Trade-offs
- If the registry is treated as just another document, the architecture problem returns. Mitigation: make it machine-readable and validate it in CI later.
- If prompts are reclassified without ownership rules, engineers will keep consuming reference-only assets as runtime assets. Mitigation: add explicit ownership and classification rules.
- If GitNexus is delayed indefinitely, hidden coupling will remain partially manual. Mitigation: require a fallback mirror indexing path.

## Migration Plan
1. Publish the architecture inventory, registry draft, prompt classification, GitNexus decision, and migration ADR.
2. Freeze high-value module ownership and runtime navigation rules.
3. Add compatibility façades and ownership tags before moving files.
4. Promote real runtime prompt assets into explicit module-owned locations.
5. Enable GitNexus indexing for the canonical repo and reconcile registry dependency edges with graph truth.
6. Extract a reusable future-project skeleton after the registry stabilizes.
