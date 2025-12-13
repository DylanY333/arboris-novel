# RAG Setting Evaluator Specification v1 (NS-EVAL-003)

## 1. Purpose
- Provide a spec-only harness to quantify whether current embedding, rerank, and hybrid weighting settings are robust, stable, and controllable for Orchestrator v3 ranking.
- Deliver reproducible evaluation signals (precision@k, stability, drift) that gate rollout and guide Search Debug v2/v3 investigations without prescribing concrete model implementations.

## 2. Scope and Positioning
- Scope: ranking-layer evaluation only (retrieval + rerank + hybrid scoring); generation quality is out of scope.
- Position: runs on curated golden questions before rollout of new embeddings, rerankers, or hybrid alpha/beta, and after model/template updates to detect regressions.
- Dependencies: uses Search Debug v2/v3 traces and Evaluator Spec v1 (NS-EVAL-001) outputs when available for context, but SHALL operate with retrieval logs alone.

## 3. Inputs
- Golden query set: question text, intent cluster, difficulty, canonical answer(s), and expected document IDs/snippets per k.
- Candidate settings: embedding model/version, reranker model/version, hybrid weights (alpha/beta), retrieval config (k, filters), and any preprocessing flags.
- Baseline settings: previous production bundle (embedding + reranker + alpha/beta) for drift comparison.
- Evidence: retrieval results, rerank scores, hybrid scores, and any evaluator rationales tied to result IDs.

## 4. Outputs and Metrics
- Precision@k estimates (per k and per intent cluster) with confidence intervals and minimum sample counts surfaced.
- Hybrid stability signals: rank agreement/overlap across alpha/beta sweeps and detection of unstable regions.
- Drift detection signals: delta vs. baseline for precision@k, score distributions, and affected query clusters with effect sizes.
- Reporting: human-readable report plus machine-readable summary for Orchestrator v3 gating (pass/fail per metric, failing queries/examples).

## Builder Summary
- Build an evaluation harness that runs the golden query set against candidate RAG settings, computes precision@k with CIs, and segments results by intent cluster/difficulty.
- Sweep alpha/beta within configured bounds, measure rank agreement/overlap, and surface the stable operating region plus instability alerts.
- Compare candidate vs. baseline bundles to flag drifts (metric deltas, score distribution shifts, impacted clusters) with thresholds and gating verdicts.
- Emit an artifact consumable by Search Debug v2/v3 and Orchestrator v3 rollout gates, including failing queries and reproducible configs.

## ADDED Requirements
### Requirement: RAG-Setting-Golden-Set
The evaluator MUST maintain a versioned golden query set containing question text, intent cluster, difficulty, canonical answer(s), and expected top-k document IDs/snippets, and it SHALL enforce coverage across core intents before any run.

#### Scenario: Golden set coverage enforced
- **WHEN** an evaluation run is requested
- **THEN** the evaluator SHALL load the latest approved golden set version, verify that each intent cluster has the required minimum queries, and block the run with a coverage error if any cluster is under the threshold.

### Requirement: RAG-Setting-Precision-Estimation
The evaluator MUST compute precision@k (at least k ∈ {1, 3, 5}) for each candidate setting, report per-cluster and aggregate values with 95% confidence intervals, and record sample sizes; runs with insufficient samples SHALL be marked inconclusive rather than passing.

#### Scenario: Precision reported with confidence
- **WHEN** a candidate bundle completes evaluation on the golden set
- **THEN** the report SHALL include precision@1/3/5 with 95% CIs and sample counts for each intent cluster and overall, and any cluster with samples below the minimum SHALL be flagged inconclusive (not treated as a pass).

### Requirement: RAG-Setting-Hybrid-Stability
The evaluator MUST sweep alpha/beta across a configured grid, compute rank agreement (e.g., Kendall’s tau or top-k intersection) between neighboring weight pairs, and identify stable regions where agreement exceeds the stability threshold; unstable regions SHALL be called out with the affected queries.

#### Scenario: Stability region identified
- **WHEN** alpha/beta are swept over the configured grid
- **THEN** the evaluator SHALL output the stability threshold used, list the alpha/beta ranges that meet it, and enumerate queries whose rankings diverge beyond the threshold so rerank/hybrid tuning can focus on them.

### Requirement: RAG-Setting-Drift-Detection
The evaluator MUST compare candidate vs. baseline bundles for embeddings, rerankers, and hybrid weights, detecting drifts via deltas in precision@k, shifts in score distributions, and intent clusters with effect sizes above a configured limit; detected drifts SHALL block rollout until reviewed.

#### Scenario: Drift flagged on model swap
- **WHEN** the embedding model is swapped and precision@5 drops more than the allowed delta for any intent cluster
- **THEN** the evaluator SHALL mark the run as drift-detected, include the clusters and queries with the largest drops, and emit a blocking status for rollout.

### Requirement: RAG-Setting-Reporting-and-Gating
The evaluator MUST emit a reproducible report and machine-readable summary containing the evaluated configuration (embedding/reranker versions, alpha/beta, retrieval params), metric outcomes, stability regions, drift findings, and a gate verdict consumable by Orchestrator v3 and Search Debug v2/v3.

#### Scenario: Gate verdict exported
- **WHEN** an evaluation run finishes
- **THEN** the evaluator SHALL produce a report that lists the tested configs, metrics, stability and drift results, and a gate verdict (pass/fail/inconclusive) that Orchestrator v3 can use to allow or block rollout, with links to failing queries/examples for debugging.
