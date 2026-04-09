## Context
The governed autoflow and family history are no longer the main bottleneck. The real bottleneck is that the product repo still cannot explain itself without external evidence bundles. Docker truth, registry lineage, locator navigation, prompt ownership, and legacy replacements all need to converge inside the main repo.

## Goals / Non-Goals
- Goals:
  - Make the main repo the primary reading layer for module/code/prompt/task navigation.
  - Lock Docker runtime truth to the default MySQL complete graph.
  - Make cross-doc truth machine-checkable.
- Non-Goals:
  - Finish every product feature.
  - Fully integrate Novel Decomp into the runtime chain.
  - Add any new authority extension.

## Decisions
- Decision: keep `docs/ssot/novel_system_module_registry_v4.json` as the active registry instead of creating `v14`.
- Decision: generate derived convergence artifacts from the active registry plus evidence truth, instead of hand-maintaining five drifting documents.
- Decision: treat `plane_import/audit/v3` as evidence only, not as the product architecture reading layer.
- Decision: classify `backend/prompts/220个/*` as reference-only in both docs and Docker truth.
- Decision: stop assuming SQLite/app-only Docker defaults; the default runtime contract is `app + db` with `mysql`.

## Risks / Trade-offs
- The OpenSpec CLI is not currently available on macA PATH, so structural compliance will be enforced by file layout and repo tests instead of `openspec validate`.
- `docs/module_maps/*` are still referenced by some guard/release scripts, so deprecation must be replacement-first rather than immediate deletion.
- Data ingest is still partially truthful; exposing Novel Decomp in navigation without chain proof is intentional and must remain marked as blocking.

## Migration Plan
1. Enrich the active registry and locator so navigation stops depending on `module_maps`.
2. Land the convergence artifacts inside the main repo.
3. Align Docker defaults, mounts, and image contents with prompt/hotcore truth.
4. Freeze legacy items into a deprecation matrix with replacements and removal conditions.
5. Keep any unresolved runtime truth as explicit blocking gaps instead of silently promoting them.
