# 🧱 External Memory Reconciliation — Module 2 (Template Layer) v1

This document reconciles:
1) Authoritative Baseline (user backup) — preserved as-is
2) Repo-Verified Reality (evidence snapshot: tags/guards/commits)
3) Reconciled Status Table (Final)

Rules:
- Baseline is authoritative for intent and planning.
- Repo evidence (tag + guard + freeze log) is authoritative for "Final: Done".
- If repo evidence contradicts baseline status, Final status must follow repo evidence.
- This file is v1; if structure changes, create v2 (do not rewrite v1).

---

## 1) Authoritative Baseline (User Backup)

### T1 — Pattern Inputs
- NS-RAG-040 Pattern Miner Spec v1 (Done)
- NS-RAG-043 Scene Beat Extractor Spec (Done)
- NS-RAG-043-Impl Scene Beat Extractor Implementation (Doing)
- NS-RAG-044 Conflict Pattern Detector Spec (Done)
- NS-RAG-044-B Conflict Ruleset Library Spec (Done)
- NS-RAG-044-C Conflict→Template Ranking Rules Spec (Done)

### T2 — Template Builder v2
- NS-RAG-041 Template Library Builder Spec (Phase 1) (Done)
- NS-RAG-045 Template Library Builder v2 Spec (CE+TOON) (Done)
- NS-RAG-045-Impl Template Library Builder v2 Implementation (Backlog)
- NS-RAG-047 Template Lifecycle & Versioning Spec (Backlog)
- NS-RAG-047-Impl Template Lifecycle & Versioning Impl (Backlog)

### T3 — Template Ranking
- NS-RAG-046 Template Ranking & Quality Scoring Impl (Done)

### T4 — Writing Knowledge Library
- NS-SYS-906 Writing Knowledge Library Spec v1 (Backlog)
- NS-SYS-906-Impl Writing Knowledge Library Importer v1 (Backlog)
- NS-EVAL-006 Writing Knowledge → Evaluator Signals Spec (Backlog / Optional)

Priority (Baseline v5):
1) NS-RAG-045-Impl
2) NS-SYS-906
3) NS-SYS-906-Impl
4) NS-RAG-047
5) NS-RAG-047-Impl
6) NS-EVAL-006 (Optional)

---

## 2) Repo-Verified Reality (Evidence Snapshot)

This section is append-only. To refresh snapshot, re-run commands and append a new block.

### 2A) Tags
Run:
- git tag --list "NS-RAG-*" | sort
- git tag --list "NS-SYS-*" | sort
- git tag --list "NS-EVAL-006*" | sort

### 2B) Guard scripts
Run:
- find scripts/guards -maxdepth 1 -type f -name "ns_rag_*" -print | sort || true
- find scripts/guards -maxdepth 1 -type f -name "ns_sys_*" -print | sort || true
- find scripts/guards -maxdepth 1 -type f -name "ns_eval_006*" -print | sort || true

### 2C) Commits (keyword scan)
Run:
- git --no-pager log --oneline --decorate -n 400 | rg -n "NS-RAG-|NS-SYS-906|Template Builder|template_ranking|pattern_miner|beat_extractor|conflict" || true

---

## 3) Reconciled Status Table (Final)

Evidence policy for "Final":
- Final=Done requires (tag on main) AND (guard script exists & passes).
- If only commits exist (no tag/guard), Final must remain TBD/Backlog (commit-only evidence).

Legend:
- Baseline: from user backup
- Repo: {tag/guard/commit-only/none}
- Final: Done / Doing / Backlog / Optional / Infra-only / TBD

| Track | Task | Baseline | Repo Evidence | Final |
|------:|------|----------|--------------|-------|
| T1 | NS-RAG-040 | Done | TBD | TBD |
| T1 | NS-RAG-043 | Done | TBD | TBD |
| T1 | NS-RAG-043-Impl | Doing | TBD | TBD |
| T1 | NS-RAG-044 | Done | TBD | TBD |
| T1 | NS-RAG-044-B | Done | TBD | TBD |
| T1 | NS-RAG-044-C | Done | TBD | TBD |
| T2 | NS-RAG-041 | Done | TBD | TBD |
| T2 | NS-RAG-045 | Done | TBD | TBD |
| T2 | NS-RAG-045-Impl | Backlog | TBD | Backlog |
| T2 | NS-RAG-047 | Backlog | TBD | Backlog |
| T2 | NS-RAG-047-Impl | Backlog | TBD | Backlog |
| T3 | NS-RAG-046 | Done | TBD | Infra-only |
| T4 | NS-SYS-906 | Backlog | TBD | Backlog |
| T4 | NS-SYS-906-Impl | Backlog | TBD | Backlog |
| T4 | NS-EVAL-006 | Backlog/Optional | TBD | Optional |

Notes:
- "Infra-only" is used for cross-layer infrastructure (e.g., ranking) that supports Template Layer but is not itself a Template Library Builder.
- Promote any Final status only after tag+guard evidence exists.


## 2A) Evidence Snapshot: tags (run 2025-12-21T16:45:01Z)
```text
```

## 2B) Evidence Snapshot: recent commits (run 2025-12-21T16:45:01Z)
```text
2:51c8b51 docs(module_maps): add Module 2 Template reconciliation v1 (baseline + status table)
3:bd6d46f docs(module_maps): add Module 2 Template reconciliation v1 (baseline + repo snapshot)
21:4914a5c (task/NS-EVAL-005-Impl-v1) spec(eval): add Pattern Fit Scorer weights SSOT v1
23:e17edf1 spec(eval): add Pattern Fit Scorer outputs SSOT v1
24:6ef9023 spec(eval): add Pattern Fit Scorer inputs SSOT v1
```

## 2C) Evidence Snapshot: available guard scripts (run 2025-12-21T16:45:01Z)
```text
```
