# Webnovel-writer -> Novel System Integration Map v1

## Scope and Non-goals
- Scope: absorb design patterns only (contracts, workflow gates, data lifecycle, operations playbooks).
- Non-goal: copy any GPL implementation, prompts, scripts, or module code.
- License boundary: source repo is GPL-3.0 and remains isolated under `_gpl` path.

## Evidence and Provenance
- Third-party repo: `https://github.com/lingfengQAQ/webnovel-writer.git`
- Snapshot commit: `af21db4580fec34ab69cf5e646c14a96dc30d7a2`
- Isolated clone: `/Users/dylanyeh/Dev/ThirdParty/_gpl/webnovel-writer`
- Provenance file: `/tmp/wbw_dl_ff1WjL/provenance/provenance.json`
- Static review file: `/tmp/wbw_review_bz5mBT/review_report.md`
- Review mode: static only (no dependency install, no workflow execution).

## Design takeaways
### Architecture
- Command-router pattern decouples user command surface from backend module churn.
- Writer pipeline benefits from explicit step ownership and resumable task state.
- Runtime data split into hot state, searchable index, and retrieval vectors is practical for long-running serial workflows.

### Data flow
- Input: chapter intent + outline + state context.
- Processing: retrieval policy selection, drafting, review, state/index/vector updates.
- Output: chapter artifact + state mutation receipt + observability events.

### Invariants
- Never mutate critical state without backup + atomic write.
- Resume only from validated checkpoint and artifact integrity.
- Degrade retrieval mode safely when embedding/rerank service is unavailable.

### Ops and recovery
- Runbooks for index rebuild, vector rebuild, health checks, and interrupted-task recovery are first-class.
- Persistent call trace is useful for postmortem and SLA reporting.

## Mapping to Novel System modules
| Third-party concept (design only) | Novel System module target | Self-developed integration contract |
|---|---|---|
| unified command router | WritingDesk + StoryEngine | `writer_pipeline_request_v1` + deterministic command dispatch |
| workflow state + step owner | StoryEngine + W3 governance | `writer_pipeline_state_v1` with step id, owner, heartbeat, retry |
| context/retrieval policy switch | Ingest + NovelMemory + Evaluator | `retrieval_policy_v1` with fallback path + gate reason |
| atomic state mutation + restore | NovelMemory | `memory_mutation_receipt_v1` with before/after hash + rollback token |
| backup/archive health operations | W3 governance + runbooks | `writer_ops_receipt_v1` + periodic maintenance gates |
| workspace->project binding | WritingDesk + StoryEngine | `workspace_project_binding_v1` with explicit root validation |

## Integration boundaries (GPL-safe)
- No code copy boundary:
  - Prohibited: copying scripts, module internals, prompts, checker logic text, tests.
  - Allowed: abstract architecture ideas, contracts, state machine structure, gate design.
- Process boundary:
  - Third-party repo stays in `/Users/dylanyeh/Dev/ThirdParty/_gpl/*` and never vendored into core repo.
  - Any benchmark or comparison runs are performed in isolated environment with separate evidence logs.
- Optional isolated-tool mode:
  - If needed, run third-party CLI as an external black-box process with explicit adapters and no source integration.

## Concrete backlog
### P0 (compliance + foundation)
- Add third-party dependency evidence gate (repo URL, commit, license, hash list) as fail-closed.
- Add SBOM baseline gate for main repo and runtime dependencies before writer pipeline rollout.
- Define writer pipeline contracts (`request/state/receipt/retrieval-policy`) in `docs/contract`.
- Introduce pipeline state machine guard script with checkpoint integrity verification.

### P1 (execution quality)
- Implement retrieval policy fallback ladder (`hybrid -> bm25`) with explicit reason codes.
- Add mutation transaction receipts for NovelMemory writes and evaluator feedback writes.
- Add recovery runbook and automation for interrupted chapter generation.

### P2 (optimization)
- Add drift detector across state/index/vector stores with periodic reconciliation reports.
- Add observability timeline (step latency, failure taxonomy, retry reasons) for writer pipeline.
- Add archive/compaction policy for long-running projects with retention SLA.

## Recommended acceptance checks
- Contract checks:
  - All new writer contracts validated against JSON schema in CI.
- Gate checks:
  - Missing dependency evidence OR missing SBOM baseline must fail closed.
  - Invalid checkpoint must block resume path and produce failure receipt.
- Legal checks:
  - `git diff --name-only` for this effort includes only docs/json artifacts.

## Out-of-scope implementation note
- This document is design-only synthesis and does not include or embed GPL source code.
