# 🧱 External Memory Reconciliation — Module 9 (Debug & Observability) v1

This document reconciles:
1) Authoritative baseline (user backup) — SOURCE OF TRUTH for intended plan
2) Repo-verified reality (tags/guards/commits) — append-only evidence snapshots
3) PM corrections — only applied when backed by repo evidence (tag+guard) or an explicit PM decision record

Rules:
- Baseline section is preserved as-is (do not rewrite it).
- Evidence snapshots are append-only (never edit old snapshots).
- If a baseline status conflicts with repo evidence:
  - Repo wins ONLY when there is tag + guard entrypoint on main.
  - Otherwise keep baseline as historical and mark Final as TBD/partial.

---

## 1) Authoritative Baseline (User Backup)

# ============================================
# 🧱 Module 9 — Debug & Observability Layer
# 目標：把 Data / Template / Orchestrator / StoryEngine / Evaluator / DB 的「決策與錯誤」
#      都變成可觀測、可追蹤、可解釋的資訊（工程師＋作者共用）
# 對應主軸：Data → Template → Orchestrator → StoryEngine → Evaluator → 修訂
# ============================================

# ===============================
# Dbg1 — RAG / Ranking Debug（Search / Trace / Surface / Movement）
# ===============================

# 已有 RAG Debug 基礎
NS-RAG-011      Search Debug v2                          (Done)
# - score breakdown（vector / keyword / hybrid）
# - matched terms & positions

NS-RAG-012      Trace Debug v3（core schema/engine）     (Ready)
# - 定義 trace 結構與基礎解釋流程（filter / weighting / scoring steps）

NS-RAG-012-B    Search Trace Debug v3（Rank Surface + UI） (Done)
# - Rank Surface + UI Spec（顯示 ranking 相關視覺資訊）

NS-RAG-012-C    Ranking Surface Analyzer Spec            (Done)
# - 定義 score surface sampling（vector/keyword/hybrid）、movement trace、query/corpus-level 視覺化

NS-RAG-012-D    Ranking Surface Analyzer Impl            (Done)
# - 實作 surface sampling + ranking movement trace，不改 scoring formula

# 建議新增（RAG Debug Suite 總 Spec）
NS-RAG-020      RAG Debug Suite Spec                     (Backlog)
# - 整合 011 / 012 / 012-C / 012-D 為一套 Suite：
#   - Search Debug / Trace / Surface / Movement
# - 明確 trace schema；說明如何被 Orchestrator / Debug UI 使用

# ===============================
# Dbg2 — StoryEngine / Workflow Debug
# ===============================

NS-SE-004       Context Inspector v1                     (Done)
# - 顯示合併後 context：characters / worldbook / template / RAG hits / evaluator / orchestrator trace

NS-SE-006       Story Debug Panel v2                     (Doing)
# - 提供一個「樹狀 view + timeline view」：
#   Novel → Chapter → Scene 的 context & trace

NS-SE-007       Payload Diff v2                          (Done)
# - 支援比較 payload_v2 / payload_v3 或兩次生成的差異

NS-SE-008       StoryEngine Debug Glue Spec              (Done)
# - 定義 Inspector + Diff + Trace 如何整合
# - 串連 RAG / Orchestrator / Evaluator 的 debug data

NS-SE-008-Impl  StoryEngine Debug Glue Implementation    (Backlog)
# - 實作：
#   - 把 payload_v3 + orchestrator_trace + evaluator_context 整合到 Debug Panel
#   - 讓你能一次看到完整「生成決策流」

# ===============================
# Dbg3 — DB / Infra QA & Health（DBQA Pipeline）
# ===============================

# 這部分屬於 DBQA Layer 的一部分，但從 Debug 視角仍需引用：
NS-QA-DB-001    DB Config + Init QA Harness v1           (Done)
NS-QA-DB-001-A  Smoke Test /api/health                   (Done)
NS-QA-DB-001-B  Admin Credential Edge Cases Tests        (Done)
NS-QA-DB-001-C  CI Matrix（sqlite-only + mysql-mocked）  (Done)
NS-QA-DB-001-D  Full Pipeline Integration Spec           (Done)

# 說明（Dbg3 職責）：
# - Config→Init→Admin→Boot→Smoke→CI 全流程的 fail-fast 行為
# - 任何 DB 問題在啟動/CI 階段就暴露，不留到 runtime
# Architect 評估：Dbg3 現階段不需新增任務，專注維護既有 Spec/實作同步。

# ===============================
# Dbg4 — Evaluator / Quality Debug
# ===============================

# 已有 Evaluator Specs & Impl：
NS-EVAL-001     Scene Evaluator Spec v1                  (Done)
NS-EVAL-001-Impl Scene Evaluator Implementation          (Done)
NS-EVAL-002     Pattern Fit Scorer Spec                  (Done)
NS-EVAL-003     RAG Setting Evaluator Spec               (Done)
NS-EVAL-004     Scene Quality Predictor Spec             (Done)
NS-EVAL-005     Revision Advisor Spec                    (Done)

# Debug 層目標：
# - 讓你看得清楚每個維度（hook/pacing/conflict/emotion/clarity）如何算出來
# - 讓作者理解「為什麼被扣分」與「應該怎麼改」

# 建議新增 Evaluator Debug 視圖 Spec
NS-EVAL-D01     Evaluator Debug View Spec                (Backlog)
# - 定義 UI/資料結構：
#   - 雷達圖：5 維分數（hook/pacing/conflict/emotion/clarity）
#   - 梯度 / textual breakdown（為什麼扣分）
#   - 對應 Revision Advisor 建議項目
# - 整合：
#   - evaluator_context（from payload_v3）
#   - EVAL-001/002/004/005 outputs

# ===============================
# 🔑 Debug & Observability Layer 優先建議順序（v5）
# ===============================

# 第一階：強化 StoryEngine 端 debug 能力
1. NS-SE-008-Impl   StoryEngine Debug Glue Implementation

# 第二階：整理 RAG Debug 為一套完整 Suite
2. NS-RAG-020       RAG Debug Suite Spec
#   - 把 011 / 012 / 012-C / 012-D 行為統一到一份 Spec 中
#   - 定義 trace / surface / movement 的對外 schema

# 第三階：補 Evaluator Debug 視圖
3. NS-EVAL-D01      Evaluator Debug View Spec

# DBQA 部分（Dbg3）目前已達高成熟度：
# - 只需隨 infra 變化更新既有 Spec / 測試，不需額外大量新任務。

# 完成上述後，Debug Layer 將具備：
# - RAG 側：Search / Trace / Surface / Movement 全面可視化
# - StoryEngine 側：從 context → payload → trace → diff 的完整 debug flow
# - DB 側：Config → Init → Admin → Boot → CI 的教科書級 QA safety net
# - Evaluator 側：清楚理解每一分數與修訂建議的來源，支援精準優化

---

## 2) Repo-Verified Reality (Append-only Evidence Snapshots)

Status: PARTIALLY RECONCILED (until tag+guard evidence exists on main)

Do not edit snapshot blocks below once appended.

---

## 3) PM Corrections (Only if backed by evidence)

Rules:
- Record PM corrections as bullet points with:
  - What changed
  - Why (PM decision)
  - Evidence requirement (tag+guard OR explicit PM decision record)
- If no evidence yet: keep as "pending".

## Evidence Snapshot (Module 9) run 2025-12-22T04:07:25Z

### Tags (Debug/Observability related)
```text
NS-EVAL-003-Impl-v4
NS-EVAL-004-Delta-Algorithm-v1-Fix2
NS-EVAL-004-Delta-IO-v1
NS-EVAL-004-Delta-Weights-v1
NS-EVAL-004-Impl-v1
```

### Recent commits (debug keywords)
```text
30:d9f998c (tag: NS-EVAL-004-Impl-v1) eval: NS-EVAL-004 scene_quality_predictor v1 (SSOT-aligned) + guard v1
31:d06c6ec (NS-EVAL-003-Delta-ImplPaths-v1) chore(release): add freeze worklog + hard-checks before append
32:247db8b (tag: NS-EVAL-004-Delta-Algorithm-v1-Fix2) spec(eval): freeze EVAL-004 algorithm SSOT v1 + guard
33:58a2927 (tag: NS-EVAL-004-Delta-Weights-v1) spec(eval): freeze EVAL-004 weights SSOT v1
34:09ce888 (tag: NS-EVAL-004-Delta-IO-v1) spec(eval): freeze EVAL-004 IO SSOT v1
37:bccc204 (tag: NS-EVAL-003-Impl-v4) eval: NS-EVAL-003 rag_setting_evaluator v1 (SSOT-aligned) + guard v4
38:4914a5c (task/NS-EVAL-005-Impl-v1) spec(eval): add Pattern Fit Scorer weights SSOT v1
39:9785eca ops(guards): add script-only evidence runner for NS-EVAL-002-Impl-v1
```

### Guard scripts present (ns_rag/ns_se/ns_wf/ns_eval/ns_qa_db)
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
