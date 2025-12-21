# 🧱 External Memory Reconciliation — Module 2 (Template Layer) v1

This document reconciles:
1) User-maintained Module 2 backup (authoritative baseline, may be outdated)
2) Repo-verified reality (tags/guards/commits) — appended as evidence snapshots
3) PM corrections discovered during execution — appended only when backed by evidence

Rules:
- Baseline section is preserved as-is (do not edit baseline semantics).
- Evidence snapshots are append-only.
- If reality changes materially, create module2_template_reconciliation_v2.md (do not rewrite v1).

---

## 1) Authoritative Baseline (User Backup)

# ============================================
# 🧱 Module 2 — Template Layer（從資料到套路的心臟）
# 目標：把「1 萬本小說的模式 + 220 提示詞 + 寫作技巧」壓成可重用模板庫
# 對應主軸：Data → Template → Orchestrator → StoryEngine → Evaluator
# ============================================

# ===============================
# T1 — Pattern Inputs（Pattern 層輸入）
# ===============================
NS-RAG-040   Pattern Miner Spec v1                        (Done)
NS-RAG-043   Scene Beat Extractor Spec                    (Done)
NS-RAG-043-Impl Scene Beat Extractor Implementation       (Doing)
NS-RAG-044   Conflict Pattern Detector Spec               (Done)
NS-RAG-044-B Conflict Ruleset Library Spec（rules/weights）(Done)
NS-RAG-044-C Conflict→Template Ranking Rules Spec         (Done)

# ===============================
# T2 — Template Builder v2（模板組裝）
# ===============================
NS-RAG-041   Template Library Builder Spec（Phase 1）      (Done)
NS-RAG-045   Template Library Builder v2 Spec（CE+TOON）   (Done)
NS-RAG-045-Impl Template Library Builder v2 Implementation (Backlog)

NS-RAG-047   Template Lifecycle & Versioning Spec         (Backlog)
NS-RAG-047-Impl Template Lifecycle & Versioning Impl      (Backlog)

# ===============================
# T3 — Template Ranking（模板排序）
# ===============================
NS-RAG-044-C Conflict→Template Ranking Spec               (Done)
NS-RAG-046   Template Ranking & Quality Scoring Impl      (Done)

# ===============================
# T4 — Writing Knowledge Library（220 提示詞＋技巧庫）
# ===============================
NS-SYS-906   Writing Knowledge Library Spec v1            (Backlog)
NS-SYS-906-Impl Writing Knowledge Library Importer v1     (Backlog)
NS-EVAL-006  Writing Knowledge → Evaluator Signals Spec   (Backlog / Optional)

# ===============================
# 🔑 Template Layer 優先建議順序（v5）
# ===============================
# 1. NS-RAG-045-Impl
# 2. NS-SYS-906
# 3. NS-SYS-906-Impl
# 4. NS-RAG-047
# 5. NS-RAG-047-Impl
# 6. NS-EVAL-006 (Optional)

---

## 2) Repo-Verified Reality (Evidence Snapshot)

This section is append-only evidence produced by commands below. Do not edit snapshot blocks.

---

## 3) Reconciled Status Table (to be filled after evidence)

| Track | Task | Baseline | Repo | Final |
|------|------|----------|------|-------|
| T1 | NS-RAG-040 | Done | TBD | TBD |
| T1 | NS-RAG-043 | Done | TBD | TBD |
| T1 | NS-RAG-043-Impl | Doing | TBD | TBD |
| T1 | NS-RAG-044 | Done | TBD | TBD |
| T1 | NS-RAG-044-B | Done | TBD | TBD |
| T1 | NS-RAG-044-C | Done | TBD | TBD |
| T2 | NS-RAG-041 | Done | TBD | TBD |
| T2 | NS-RAG-045 | Done | TBD | TBD |
| T2 | NS-RAG-045-Impl | Backlog | TBD | TBD |
| T2 | NS-RAG-047 | Backlog | TBD | TBD |
| T2 | NS-RAG-047-Impl | Backlog | TBD | TBD |
| T3 | NS-RAG-046 | Done | TBD | TBD |
| T4 | NS-SYS-906 | Backlog | TBD | TBD |
| T4 | NS-SYS-906-Impl | Backlog | TBD | TBD |
| T4 | NS-EVAL-006 | Backlog/Optional | TBD | TBD |


## Evidence Snapshot (run 2025-12-21T16:11:08Z)

### Tags
```text
NS-EVAL-003-Impl-v4
NS-EVAL-004-Delta-Algorithm-v1-Fix2
NS-EVAL-004-Delta-IO-v1
NS-EVAL-004-Delta-Weights-v1
NS-EVAL-004-Impl-v1
```

### Recent commits (Template/Pattern/Ranking keywords)
```text
```

### Guard scripts (if any)
```text
scripts/guards/ns_eval_002_impl_v1_run_all.sh
scripts/guards/ns_eval_003_canonical_paths_v1_run_all.sh
scripts/guards/ns_eval_003_delta_constants_v1_run_all.sh
scripts/guards/ns_eval_003_impl_v4_run_all.sh
scripts/guards/ns_eval_004_delta_algorithm_v1_run_all.sh
scripts/guards/ns_eval_004_delta_io_v1_run_all.sh
scripts/guards/ns_eval_004_delta_weights_v1_run_all.sh
scripts/guards/ns_eval_004_impl_v1_run_all.sh
```
