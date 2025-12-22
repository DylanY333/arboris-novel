# 🧱 External Memory Reconciliation — Module 3 (Orchestrator) v1

This document is an external memory reconciliation artifact for Module 3.
It merges:
1) User-maintained Module 3 backup (authoritative baseline)
2) Repo-verified reality (tags / guards / commits) — evidence snapshot
3) Reconciliation notes (differences / gaps) — to be filled after evidence review

Rules:
- Preserve baseline semantics.
- Do NOT rewrite v1; create v2 for future revisions.
- Evidence snapshot blocks are append-only.

---

## 1) Authoritative Baseline (User Backup)

# ============================================
# 🧱 Module 3 — Orchestrator Layer（場景取材中樞）
# 目標：把「模板＋資料＋世界觀＋角色＋作者意圖＋評估」→ 場景取材包（Material Package）
# 對應主軸：Data → Template → Orchestrator → StoryEngine → Evaluator
# ============================================

# ===============================
# O1 — AuthorSceneRequest & Intent Schema
# ===============================

# 已有（散落在多個 Spec 中）
# NS-RAG-013 / 014 / 015 的 schema（v1/v2/v3）
# NS-WF-001 Scenario Flow Spec
# NS-SYS-903 StoryEngine Glue Spec

# 需要統一：
NS-RAG-016       AuthorSceneRequest Schema Spec          (Backlog)
NS-RAG-016-Impl  AuthorSceneRequest Validator v1         (Backlog)

# ===============================
# O2 — Query Planner & Multi-Source Collector
# ===============================

NS-RAG-017       Orchestrator Query Planner Spec         (Backlog)
NS-RAG-017-Impl  Query Planner Service v1                (Backlog)

# ===============================
# O3 — Multi-Objective Ranking & Material Grouping
# ===============================

NS-RAG-015       Orchestrator v3 Spec（Intent/Eval-aware） (Done)
NS-RAG-015-Impl  Orchestrator v3 Implementation           (Done)
NS-RAG-046       Template Ranking Implementation          (Done)

NS-RAG-018       Material Grouping Spec                   (Backlog)
NS-RAG-018-Impl  Material Grouping Service                (Backlog)

# ===============================
# O4 — Traces / Debug / Surface + Workflow Integration
# ===============================

NS-RAG-019       Orchestrator Trace & Explain Spec        (Backlog)
NS-RAG-019-Impl  Trace Builder v1                         (Backlog)
NS-SE-008-Impl   StoryEngine Debug Glue Implementation    (Backlog)

# ===============================
# O5 — Workflow / StoryEngine / Evaluator Integration
# ===============================

NS-WF-001         Scenario Flow Spec                      (Done)
NS-WF-002         Auto-RAG-in-StoryEngine Impl             (Done)
NS-WF-003         StoryEngine Payload v3 Impl              (Done)
NS-WF-004         Evaluator Preview Spec                   (Done)
NS-WF-004-Impl    Evaluator Preview UI/Backend             (Backlog)

# ===============================
# 🔑 Orchestrator Layer 優先建議順序（v5）
# ===============================

1. NS-RAG-016
2. NS-RAG-016-Impl
3. NS-RAG-017
4. NS-RAG-017-Impl
5. NS-RAG-018
6. NS-RAG-018-Impl
7. NS-RAG-019
8. NS-RAG-019-Impl
9. NS-SE-008-Impl

---

## 2) Repo-Verified Reality (Evidence Snapshot)

This section is append-only evidence produced by commands below. Do not edit snapshot blocks.


## 2A) Evidence Snapshot: tags (run 2025-12-21T15:36:54Z)


## 2B) Evidence Snapshot: recent commits (run 2025-12-21T15:36:54Z)


## 2C) Evidence Snapshot: available guard scripts (run 2025-12-21T15:36:54Z)

## 2A) Evidence Snapshot: tags (run '')

```text



```

## 2B) Evidence Snapshot: recent commits (run '')

```text
1:c5fff7a (HEAD -> main) chore(release): add script-only Module 3 orchestrator evidence snapshot appender
2:440ac30 docs(module_maps): add Module 3 Orchestrator reconciliation v1 (baseline + repo snapshot)
```

## 2C) Evidence Snapshot: available guard scripts (run '')

```text



```

## 2A) Evidence Snapshot: tags (run 2025-12-21T16:46:07Z)
```text
```

## 2B) Evidence Snapshot: recent commits (run 2025-12-21T16:46:07Z)
```text
4:94e5276 docs(module_maps): append Module 3 orchestrator repo evidence snapshot v1
5:c5fff7a chore(release): add script-only Module 3 orchestrator evidence snapshot appender
6:440ac30 docs(module_maps): add Module 3 Orchestrator reconciliation v1 (baseline + repo snapshot)
```

## 2C) Evidence Snapshot: available guard scripts (run 2025-12-21T16:46:07Z)
```text
```

## Evidence Snapshot (Module 3) run 2025-12-22T01:41:42Z

### Tags (Orchestrator/RAG/Workflow related)
```text
```

### Recent commits (Orchestrator keywords)
```text
14:94e5276 docs(module_maps): append Module 3 orchestrator repo evidence snapshot v1
15:c5fff7a chore(release): add script-only Module 3 orchestrator evidence snapshot appender
16:440ac30 docs(module_maps): add Module 3 Orchestrator reconciliation v1 (baseline + repo snapshot)
```

### Guard scripts present (ns_rag/ns_wf/ns_se)
```text
```

## Evidence Snapshot (Module 3) v2 run 2025-12-22T01:49:09Z

> REPAIR NOTICE: Prior snapshots may contain malformed fences or empty run markers.
> Those older blocks are preserved (append-only policy) but MUST be treated as non-authoritative.
> Use v2 and later blocks only.

### Tags (Orchestrator/RAG/Workflow related)
```text


```

### Recent commits (Orchestrator keywords)
```text
15:94e5276 docs(module_maps): append Module 3 orchestrator repo evidence snapshot v1
16:c5fff7a chore(release): add script-only Module 3 orchestrator evidence snapshot appender
17:440ac30 docs(module_maps): add Module 3 Orchestrator reconciliation v1 (baseline + repo snapshot)
```

### Guard scripts present (ns_rag/ns_wf/ns_se)
```text

```
