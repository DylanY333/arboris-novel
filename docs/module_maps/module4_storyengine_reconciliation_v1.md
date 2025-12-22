# Module 4 External Memory Reconciliation v1 — StoryEngine / Workflow (SSOT)
Status: DRAFT
Source: User backup (baseline) + repo evidence snapshot (append-only) + future PM notes.

## 1) Baseline (User Backup — Source of Truth, may be outdated)

# ============================================
# 🧱 Module 4 — StoryEngine Layer（寫作決策中樞）
# 目標：將「模板＋取材包＋角色＋世界觀＋評估」→ LLM 可控生成
# 對應主軸：Data → Template → Orchestrator → StoryEngine → Evaluator
# ============================================

# ===============================
# S1 — Payload Engine（payload_v2 / payload_v3）
# ===============================

NS-SE-001      Payload v2                                 (Done)
NS-WF-003      StoryEngine Payload v3 Implementation       (Done)
# - 以 payload_v3 作為主要 LLM input（merged + template + orchestrator + evaluator + worldbook）

# 長線補強（新任務）
NS-SE-009      Payload Versioning & Schema Evolution Spec  (Backlog)
# - 定義 payload v4/v5 遷移策略、欄位增刪規則、向後相容行為

NS-SE-010      Payload-level Caching & Reuse Spec          (Backlog)
# - 定義 Auto-RAG / Orchestrator 結果的快取策略
# - 減少重跑章節時的 pipeline 成本

# ===============================
# S2 — Workflow Glue（Auto-RAG / Scenario Flow / Evaluator）
# ===============================

NS-WF-001      Author Scenario Flow Spec                   (Done)
NS-WF-002      Auto-RAG-in-StoryEngine Implementation      (Done)
NS-WF-003      Payload v3 Implementation                   (Done)
NS-WF-004      Evaluator Preview Flow Spec                 (Done)
NS-WF-004-Impl Evaluator Preview UI/Backend Integration    (Backlog)
# - consume payload_v3.evaluator_context
# - WritingDesk 顯示 hook/pacing/conflict/emotion/clarity 預估
# - 顯示改寫建議摘要（配合 EVAL-005）

# 新增（長篇小說工程必備）
NS-WF-005      Scenario History & Revision Flow Spec       (Backlog)
# - 定義：一個章節的「多次生成歷史」如何被保存
# - Evaluator 分數 + Revision 建議如何組成場景版本控制
# - 作為長篇 Serialization Engine 的上游子模塊

# ===============================
# S3 — Debug / Inspector / Diff（開發者＋作者雙視角）
# ===============================

NS-SE-004      Context Inspector v1                        (Done)
NS-SE-006      Story Debug Panel v2                        (Doing)
NS-SE-007      Payload Diff v2                             (Done)
NS-SE-008      StoryEngine Debug Glue Spec                 (Done)
NS-SE-008-Impl StoryEngine Debug Glue Implementation       (Backlog)
# - 整合：payload_v3 + orchestrator_trace + evaluator_context
# - 在 Debug Panel 中顯示完整「生成決策流」
# - 讓作者可理解「系統為何做此選擇」
# - 讓工程師可對照 Ranking / Pattern / Eval 進行調參

# 未來 Debug UI 強化（可選）
NS-SE-D01      StoryEngine Timeline / Dataflow View Spec   (Backlog)
# - 顯示：Novel → Chapter → Scene 的 generation pipeline 時序圖
# - 非必要，但大型作品中很有用

# ===============================
# S4 — PromptEngine / LLM Interaction（提示詞與執行）
# ===============================

NS-PE-001      Prompt Registry（220 prompts 模組化）       (Done)
NS-PE-002      Prompt Param Resolver                       (Done)
NS-PE-003      Prompt Versioning                           (Backlog)
NS-PE-004      Prompt Debug View                           (Backlog)
NS-PE-010      StoryEngine Prompt Orchestration Spec       (Backlog)
NS-PE-010-Impl StoryEngine Prompt Orchestrator v1          (Backlog)
# - 實作 prompt builder：把 payload_v3 + WritingKnowledgeLibrary → 最終 LLM Prompt


# ===============================
# 🔑 StoryEngine Layer 優先建議順序（v5）
# ===============================

# 第一線（提升整體寫作體驗的關鍵）
1. NS-WF-004-Impl     Evaluator Preview Integration
2. NS-PE-010          Prompt Orchestration Spec
3. NS-PE-010-Impl     Prompt Orchestrator v1

# 第二線（Debug 與觀測性）
4. NS-SE-008-Impl     StoryEngine Debug Glue Implementation

# 第三線（長線 Architecture）
5. NS-WF-005          Scenario History & Revision Flow Spec
6. NS-SE-009          Payload Versioning & Schema Evolution
7. NS-SE-010          Payload-level Cache/Reuse Spec

# 當上述任務完成後，StoryEngine Layer 將具備：
# - 可控寫作：payload_v3 標準化 + prompt orchestrator
# - 智慧生成：取材 / 模板 / 角色 / 世界觀 / 評估 全串接
# - 可視化：全鏈路 debug（context → trace → diff）
# - 高效化：場景歷史、修訂閉環、快取與版本化

## 2) Repo-Verified Reality (Evidence Snapshot)
This section is append-only evidence produced by commands below. Do not edit snapshot blocks.

## 3) Reconciliation Notes (to be filled)
TODO:
- Compare baseline statuses vs repo tags/guards/commits.
- Repo wins for "Final Status" if evidence exists; keep baseline as historical record.


## 2A) Evidence Snapshot: tags


## 2B) Evidence Snapshot: recent commits (StoryEngine/Workflow/PromptEngine keywords)


## 2C) Evidence Snapshot: available guard scripts


## 2A) Evidence Snapshot: tags (rerun 2025-12-21T15:31:52Z)


## 2B) Evidence Snapshot: recent commits (rerun 2025-12-21T15:31:52Z)


## 2C) Evidence Snapshot: available guard scripts (rerun 2025-12-21T15:31:52Z)


## Evidence Snapshot (Module 4) run 2025-12-22T01:35:05Z

### Tags (StoryEngine/Workflow related)
```text
```

### Recent commits (StoryEngine/Workflow/PromptEngine keywords)
```text
17:ca54f66 docs(module_maps): add Module 4 StoryEngine reconciliation v1 (baseline + repo snapshot)
35:dddf8cf docs: finalize SSOT for NS-PE-GOLDEN-001 (PromptEngine Golden v1)
```

### Guard scripts present (ns_se/ns_wf/ns_pe)
```text
```
