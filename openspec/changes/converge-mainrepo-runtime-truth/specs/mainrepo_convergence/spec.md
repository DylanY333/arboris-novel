## ADDED Requirements

### Requirement: Main Repo Must Expose Converged Navigation Truth
The system SHALL provide a main-repo navigation layer that lets readers locate each surfaced Novel System module's code, prompts, UI/API surfaces, tests, runtime tier, and known gaps without using `plane_import` as the primary entrypoint.

#### Scenario: Reader finds module truth from main repo only
- **WHEN** a reader needs to inspect `ns.prompt_engine` or `ns.dbqa`
- **THEN** the main repo SHALL provide an architecture atlas, code/prompt map, expanded taskmap, and active locator output that identify the module's code paths, prompt ownership, UI/API surfaces, tests, runtime truth status, and known gaps without requiring evidence bundle navigation

### Requirement: Docker Runtime Truth Must Be Explicit And Verifiable
The system SHALL define and verify a default Docker runtime contract for Novel System, including default services, DB provider, prompt roots, hotcore roots, and the classification of reference-only prompt assets.

#### Scenario: Docker defaults are inspected
- **WHEN** a reviewer checks the Docker truth contract and compose defaults
- **THEN** the documented contract SHALL state that the default graph is `app + db`, the default DB provider is `mysql`, `/app/prompts` and `/app/knowledge_hot_core` are required runtime roots, and `backend/prompts/220个/*` remains reference-only

### Requirement: Cross-Document Truth Must Be Consistent
The system SHALL keep registry, atlas, code/prompt map, expanded taskmap, and Docker truth consistent for runtime tier, runtime truth status, prompt ownership, docker runtime roots, and known gaps.

#### Scenario: Convergence consistency audit runs
- **WHEN** the convergence verification suite runs
- **THEN** it SHALL fail if any module has conflicting runtime tier, runtime truth status, prompt ownership, docker runtime roots, or known gaps across the converged artifacts

### Requirement: Novel Decomp Must Be Navigable But Not Over-Promoted
The system SHALL classify Novel Decomp as `ns.data_ingest:novel_decomp`, and SHALL keep it marked as a runtime blocking gap until import/API chain proof exists.

#### Scenario: Novel Decomp is inspected through locator and taskmap
- **WHEN** a reader or test queries `backend/app/services/ingest/novel_decomp_engine.py`
- **THEN** the system SHALL resolve it to `ns.data_ingest:novel_decomp`, expose its code/test/spec references, and keep its execute readiness at `runtime_truth_first` unless the runtime chain has been proven
