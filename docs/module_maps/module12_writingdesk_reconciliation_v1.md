# 🧱 External Memory Reconciliation — Module 12 (WritingDesk) v1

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
# 🧱 Module 12 — WritingDesk Layer（作者工作流 / 頂層 UX）
# 目標：把「資料→模板→取材→決策→評估→修訂」變成作者摸得到的工作站體驗
# ============================================

# ===============================
# WD1 — Project / Outline / Timeline Workspace
# ===============================

# 核心職責：
# - 管理作品 / 大綱 / 章節 / 場景 / 時間線
# - 成為 AuthorSceneRequest（ASR）與 Orchestrator / StoryEngine 的入口

NS-UX-001    WritingDesk Workspace Spec v1                 (Backlog)
# - 定義主畫面：
#   - 作品列表
#   - Outline / Chapter / Scene Tree
#   - Timeline（未來）
# - 每個 scene/章節 node MUST 知道：
#   - scene_type / arc_position（來自 Template Layer）
#   - 主要角色 / squad / worldbook anchor
#   - 故事功能（hook / setup / crisis / payoff / twist）

NS-UX-001-Impl WritingDesk Workspace Implementation v1     (Backlog)
# - 前端實作基本 Workspace（列表 + 大綱 + 節點選取）
# - 與 NS-RAG-016 AuthorSceneRequest Schema 對接

# ===============================
# WD2 — Scenario & Scene Flow（NS-WF-001 為核心）
# ===============================

NS-WF-001    Author Scenario Flow Spec v1                  (Done)
# - 定義：在 StoryEngineView / WritingDesk，每個 OutlineNode / Chapter：
#   - 顯示 scene_type
#   - 顯示 Orchestrator v2/v3 的取材建議（分 group）
#   - 一鍵將 group 轉成 prompt snippet 或 context

NS-UX-002    Scene Workspace Spec v1                       (Backlog)
# - 定義「場景工作面板」：
#   - 左側：場景結構資訊（scene_type / arc_position / squad / world anchor）
#   - 中間：正在寫的場景正文（編輯器）
#   - 右側：Assist Panel（WD3）
# - 定義與 AuthorScenarioFlow 的 entry points（generate / revise）

NS-UX-002-Impl Scene Workspace Implementation v1           (Backlog)
# - 將 NS-WF-001 的 Scenario Flow 實際掛在場景面板上
# - 把「選場景 → 發起 ASR → Orchestrator v3 → StoryEngine」流程完整執行

# ===============================
# WD3 — Assist Panel（Templates / RAG / Evaluator / Revision）
# ===============================

# Assist Panel = 智能輔助欄，整合：
# - Template Layer（NS-RAG-041/045/046 + Knowledge Library）
# - Orchestrator（NS-RAG-013/014/015-Impl）
# - RAG Debug（NS-RAG-011/012/012-D）
# - Evaluator（EVAL-001-Impl / 002 / 004 / 005）
# - Worldbook / Character / Squad

NS-WF-004        Evaluator Preview Flow Spec               (Done)
NS-WF-004-Impl   Evaluator Preview UI/Backend Integration  (Backlog)
NS-UX-003        Assist Panel Spec（Template/RAG/Eval/Revision） (Backlog)
# - 定義 Assist Panel 區塊：
#   1) 場景取材包（material groups：角色背景/過去衝突/location/world_rules…）
#   2) 模板 & 節奏提示（Template summary / beats / emotional curve）
#   3) Evaluator Preview（hook/pacing/conflict/emotion/clarity）
#   4) Revision 建議（來自 Revision Advisor EVAL-005）
# - 讓作者感覺：
#   - 有策劃（Template）
#   - 有編輯（StoryEngine）
#   - 有讀者代表（Evaluator / Advisor）

NS-UX-003-Impl   Assist Panel Implementation v1            (Backlog)
# - 將 Template / Orchestrator / Evaluator / Worldbook 等資料，
#   統一顯示在 Assist Panel 中
# - 封裝一鍵操作（「插入模板」「插入取材」「採用建議」等）

# ===============================
# WD4 — Context & Debug Views（Inspector / Diff / Story-level 理解）
# ===============================

NS-SE-004       Context Inspector v1                       (Done)
NS-SE-006       Story Debug Panel v2                       (Doing)
NS-SE-007       Payload Diff v2                            (Done)
NS-SE-008       StoryEngine Debug Glue Spec                (Done)
NS-SE-008-Impl  StoryEngine Debug Glue Implementation      (Backlog)
# - 將 payload_v3 + orchestrator_trace + evaluator_context 串到 Debug Panel

NS-UX-004       WritingDesk Debug View Spec                (Backlog)
NS-UX-004-Impl  WritingDesk Debug View Implementation      (Backlog)

# ===============================
# 🔑 WritingDesk Layer 優先建議順序（v5）
# ===============================

# 第一階：讓「場景工作流」跑得通且有 AI 輔助
1. NS-UX-002         Scene Workspace Spec v1
2. NS-UX-002-Impl    Scene Workspace Implementation v1
3. NS-UX-003         Assist Panel Spec
4. NS-UX-003-Impl    Assist Panel Implementation v1
5. NS-WF-004-Impl    Evaluator Preview UI/Backend Integration

# 第二階：讓 Workspace 整體更完整
6. NS-UX-001         WritingDesk Workspace Spec v1
7. NS-UX-001-Impl    Workspace Implementation v1

# 第三階：給「作者工程師」完整觀測能力
8. NS-SE-008-Impl    StoryEngine Debug Glue Implementation
9. NS-UX-004         WritingDesk Debug View Spec
10. NS-UX-004-Impl   WritingDesk Debug View Implementation

# 完成上述，WritingDesk Layer 將具備：
# - 統一的作品/大綱/章節/場景工作空間
# - 每個場景都有完整的 Template／RAG／Worldbook／Evaluator 智能輔助
# - 作者只需操作一個 UI，即可調用 Orchestrator / StoryEngine / Evaluator / PatchFlow
# - 工程師與高階作者均能透過 Debug View 理解「整個決策流程」並持續優化系統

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

## Evidence Snapshot (Module 12) run 2025-12-22T07:08:02Z

### Tags (NS-UX/NS-WF/NS-SE related)
```text
```

### Recent commits (WritingDesk/Workflow/StoryEngine keywords)
```text
```

### Guard scripts present (ns_ux/ns_wf/ns_se)
```text
```

## Evidence Snapshot (Module 12) run 2025-12-22T07:24:06Z

### Tags (NS-UX/NS-WF/NS-SE related)
```text
```

### Recent commits (WritingDesk/Workflow/StoryEngine keywords)
```text
1:938520d (HEAD -> main) docs(module_maps): add Module 12 WritingDesk reconciliation v1 + snapshot appender
```

### Guard scripts present (ns_ux/ns_wf/ns_se)
```text
```
