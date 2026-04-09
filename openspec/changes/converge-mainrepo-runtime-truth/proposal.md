# Change: converge mainrepo runtime truth

## Why
Novel System has operational evidence and family history, but the main repo still lacks a single navigation layer that answers where modules live, which prompts they use, how Docker runtime truth works, and which legacy artifacts are no longer authoritative. This creates false convergence: documents look tidy while runtime truth, registry lineage, and task navigation remain fractured.

## What Changes
- Add a main-repo convergence layer for architecture atlas, code/prompt mapping, expanded taskmap, Docker truth, and legacy deprecation.
- Repair active registry lineage and module locator navigation so readers can move from module id to code, prompts, UI/API surfaces, and tests without using `plane_import`.
- Align Docker defaults to a MySQL complete graph and verify prompt/hotcore runtime roots through a parity check.
- Reclassify Novel Decomp under `ns.data_ingest:novel_decomp` as a runtime blocking gap until end-to-end ingest chain proof exists.

## Impact
- Affected specs: `mainrepo_convergence`
- Affected code: `docs/arch/*`, `docs/ssot/*`, `docs/taskmaps/*`, `scripts/tools/ns_module_locator_v1.py`, `deploy/docker-compose.yml`, `deploy/Dockerfile`
