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
# - 明文化完整 ASR schema（scene_type, tone, tension, pacing, emotional_arc, intent 等）
# - 定義 constraints, focus_characters, world_tags, squad, etc.
# - 消除 “前後端各有不同版本的 ASR” 問題

NS-RAG-016-Impl  AuthorSceneRequest Validator v1         (Backlog)
# - 單一路徑 validator
# - ASR canonical schema 轉換（前端→後端→Orchestrator）

# ===============================
# O2 — Query Planner & Multi-Source Collector
# ===============================

NS-RAG-017       Orchestrator Query Planner Spec         (Backlog)
# - 定義 scene_type x intent → Query profile（模板/RAG/WB/Character 的取材比例）
# - 如何分配取材 budget（例如模板 50%、世界觀 20%、小說 corpus 30%）
# - 定義 multi-source query merging

NS-RAG-017-Impl  Query Planner Service v1                (Backlog)
# - 抽離 Orchestrator v3 的 Query 計畫邏輯，形成獨立 service
# - 可單元測試、可偵錯

# ===============================
# O3 — Multi-Objective Ranking & Material Grouping
# ===============================

NS-RAG-015       Orchestrator v3 Spec（Intent/Eval-aware） (Done)
NS-RAG-015-Impl  Orchestrator v3 Implementation           (Done)
NS-RAG-046       Template Ranking Implementation          (Done)

NS-RAG-018       Material Grouping Spec                   (Backlog)
# - 定義 groups：character_backstory / previous_conflicts / location_context / world_rules / beats etc.
# - 定義 group 的排序・優先等級
# - 定義 WritingDesk UI 要看到的 group schema

NS-RAG-018-Impl  Material Grouping Service                (Backlog)
# - 實作 grouping：把 orchestrator v3 原始結果 → 結構化 material groups
# - 供 StoryEngine payload_v3.orchestrator_context / WritingDesk 使用

# ===============================
# O4 — Traces / Debug / Surface + Workflow Integration
# ===============================

NS-RAG-019       Orchestrator Trace & Explain Spec        (Backlog)
# - 定義 trace schema（decision tree, score breakdown, source lineage）
# - 定義 trace 與 Ranking Surface / Search Trace 的關係
# - 定義 Debug UI / StoryEngine Debug Panel 的渲染格式

NS-RAG-019-Impl  Trace Builder v1                         (Backlog)
# - 實作：產生完整 decision trace
# - 供 Debug Panel / Evaluator Preview / Analyzer consumption

# Glue：StoryEngine Debug Panel 使用 Orchestrator trace
NS-SE-008-Impl   StoryEngine Debug Glue Implementation    (Backlog)
# - 將 orchestrator_trace + evaluator_context + payload_v3 整合到 Debug Panel

# ===============================
# O5 — Workflow / StoryEngine / Evaluator Integration
# ===============================

NS-WF-001         Scenario Flow Spec                      (Done)
NS-WF-002         Auto-RAG-in-StoryEngine Impl             (Done)
NS-WF-003         StoryEngine Payload v3 Impl              (Done)
NS-WF-004         Evaluator Preview Spec                   (Done)
NS-WF-004-Impl    Evaluator Preview UI/Backend             (Backlog)
# - Orchestrator 與 Workflow 的主要依賴是 NS-RAG-016/017/018/019 完成後自然串接

# ===============================
# 🔑 Orchestrator Layer 優先建議順序（v5）
# ===============================

1. NS-RAG-016       AuthorSceneRequest Schema Spec
2. NS-RAG-016-Impl  ASR Validation 引擎
3. NS-RAG-017       Query Planner Spec
4. NS-RAG-017-Impl  Query Planner Service
5. NS-RAG-018       Material Grouping Spec
6. NS-RAG-018-Impl  Material Grouping Service
7. NS-RAG-019       Orchestrator Trace & Explain Spec
8. NS-RAG-019-Impl  Trace Builder v1
9. NS-SE-008-Impl   StoryEngine Debug Glue

# 完成上述，Orchestrator Layer 即具備：
# - 可機器解析的 ASR（作者意圖）
# - 獨立可測試的 Query Planner
# - 完整 Material Package Grouping
# - ranking + eval + template-aware decision chain
# - trace / explain / surface 全配套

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
