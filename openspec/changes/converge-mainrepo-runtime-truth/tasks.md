## 1. Implementation
- [x] 1.1 Add the convergence PRD/design package under `openspec/changes/converge-mainrepo-runtime-truth/`.
- [x] 1.2 Create the main-repo convergence artifacts: architecture atlas, code/prompt map, expanded taskmap, Docker truth, and legacy deprecation matrix.
- [x] 1.3 Enrich `docs/ssot/novel_system_module_registry_v4.json` with runtime tier, runtime truth status, docker roots, and corrected data ingest ownership/navigation.
- [x] 1.4 Repair `scripts/tools/ns_module_locator_v1.py` and tests so module lookup, path reverse lookup, prompt reverse lookup, and Novel Decomp navigation all work from the active registry.
- [x] 1.5 Align `deploy/docker-compose.yml`, `deploy/Dockerfile`, and root `.dockerignore` to the MySQL complete graph and prompt/hotcore runtime contract.
- [x] 1.6 Add Docker prompt parity validation and cross-doc consistency tests.
- [x] 1.7 Verify focused tests, Docker compose defaults, locator checks, and document any remaining PASS_WITH_HOLD gaps.
- [x] 1.8 Add a full-landscape blueprint and capability inventory so adjunct surfaces, planned domains, prompt ownership, and runtime gaps are visible from the main repo.

## Completion Result
- Docker image parity is recertified on macA. The former host disk-pressure hold has been removed after freeing space, rebuilding `deploy-app:latest`, and re-running Docker prompt parity to `PASS`.
- Current convergence package verdict: `PASS`.
