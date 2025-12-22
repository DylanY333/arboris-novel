# External Memory Reconciliation - Module 7 (Character) v1

This document reconciles:
1) Authoritative baseline (user backup) - SOURCE OF TRUTH for intended plan
2) Repo-verified reality (tags/guards/commits) - append-only evidence snapshots
3) PM corrections - only applied when backed by repo evidence (tag+guard) or an explicit PM decision record

Rules:
- Baseline section is preserved as-is (do not rewrite it).
- Evidence snapshots are append-only (never edit old snapshots).
- If a baseline status conflicts with repo evidence:
  - Repo wins ONLY when there is tag + guard entrypoint on main.
  - Otherwise keep baseline as historical and mark Final as TBD/partial.

---

## 1) Authoritative Baseline (User Backup)

# ============================================
# 🧱 Module 7 — Character Layer（角色驅動小說的大腦皮層）
# 目標：把角色變成「可運算的心理結構與故事弧」，並在
#       Template / Orchestrator / StoryEngine / Evaluator 四層裡一致流動
# ============================================


# ===============================
# C1 — Character Profile Core（角色真相 & 故事定位）
# ===============================

NS-CHAR-001   CharacterProfile v2                         (Done)
# - 定義角色基本欄位：姓名、年齡、背景、職業、tags 等
# - 作為角色「Ground Truth」的結構基礎

NS-CHAR-006   角色故事訊號（protagonist/antagonist flags） (Done)
# - 設定 is_protagonist / is_antagonist / is_support 等標誌
# - 提供 Template / Orchestrator / Evaluator 用來判斷角色功能

# 建議新增（未來）
NS-CHAR-010   Character Profile Versioning/Merge Spec     (Backlog)
# - 同一角色在不同草稿中的 Profile 差異如何合併
# - 與 Worldbook Entity v2（NS-WB-001）對齊（歷史人物 / NPC）


# ===============================
# C2 — CITAF / Signals / Story-Arcs（角色心理信號與弧線）
# ===============================

NS-CHAR-002   CITAF Analyzer v2                          (Done)
# - 從角色相關文字中分析：Contradictions / Instincts / Triggers / Aspirations / Fears
# - 產出可存入 Profile 的 CITAF 結構

NS-CHAR-007   Character Patch Flow Glue（CITAF→SE）      (Spec Done)
# - 定義：角色 CITAF 變更時，payload_v3.character_context 如何更新
# - 對 StoryEngine Glue（NS-SYS-903）提供角色維度的 glue 規範

# CITAF → Template Mapping（新 Spec）
NS-CHAR-008   CITAF → Template Mapping Spec              (Backlog)
# - 定義：特定 CITAF 組合對應哪些模板類型（例如黑化弧、成長弧、洗白弧）
# - 供 Template Layer / Orchestrator v3 使用

# CITAF → Evaluator Signals（新 Spec）
NS-CHAR-009   CITAF → Evaluator Signal Mapping Spec      (Backlog)
# - 定義：Evaluator 如何使用 CITAF 判斷角色行為是否符合設計弧線
# - 例如 OOC 檢測、成長/墮落弧線的合理性


# ===============================
# C3 — Patch Flow ＋ Glue（角色變化對全系統的影響）
# ===============================

NS-CHAR-003   Character Patch Flow v2 Implementation     (Doing)
# - 定義與實作角色修補流（新增/刪除/更新 CITAF / traits / arcs）
# - 應支援：patch Δ、rollback、audit trail

NS-CHAR-007   Character Patch → StoryEngine Glue          (Spec Done / Impl TBD)
# - Patch 一跑 → payload_v3.character_context MUST 同步更新
# - Glue 實作可能在 StoryEngine Layer，但對 Character 模塊而言為核心依賴

NS-CHAR-005   RAG ingest 角色資訊加強                     (Backlog)
# - 把角色 ID / role flags / CITAF tags 注入 RAG metadata
# - Patch Flow 完成後，RAG metadata 中的角色標籤 MUST 同步更新

# 與 Worldbook Patch Flow 的交集（在 Worldbook Layer 定義）
NS-WB-002     Worldbook Patch Flow Spec                  (Done)
# - 若角色部分資訊屬於 Worldbook（如歷史人物），Patch Flow 需與 WB-002 對齊


# ===============================
# C4 — UI / Tools（Character Center / Debug / Author Tools）
# ===============================

NS-CHAR-004       Character Center UI Fixes Spec          (Done)
# - 定義 Character Center 的 list/detail/CITAF/worldbook surfaces
# - 定義 Patch Flow feedback / guardrails / worldbook alignment / role/arc visibility

NS-CHAR-004-Impl  Character Center UI Fixes Implementation (Backlog)
# - 實作 Spec 定義的修正（前端為主）
# - 讓作者可視化 Profile / CITAF / arcs / relationships 以及 Patch 狀態

# 角色 Debug Panel（可選）
NS-CHAR-D01       Character Debug View Spec               (Backlog / Optional)
# - 顯示角色跨章節弧線、active CITAF、OOC 熱點等


# ===============================
# CS — Character Squad Module（角色小隊 / Party System）
# ===============================

# CS1 — Squad Schema（資料模型）
CS-001      Character Squad Schema Spec                   (Backlog)
# - 定義 squad 結構：
#   - squad_id / scene_id
#   - members: char_id, role (protagonist/antagonist/support/foil/love_interest), arc_state, citaf_active, emotional_state, goal, conflict_with[]
#   - group_goal, group_tension, power_dynamics, relationship_matrix, notes
# - 用途：Template Ranking / Orchestrator / StoryEngine / Evaluator

# CS2 — Squad Builder（自動從角色資料生成小隊）
CS-002      Squad Builder Spec                            (Backlog)
# - 定義從：
#   - outline / scene meta（focus_characters）
#   - Worldbook 關係
#   - Character arcs（NS-CHAR-003）
#   - CITAF active signals
#   自動推導角色小隊的規則

# CS3 — Squad → Orchestrator Integration
CS-003      Squad → Orchestrator Integration Spec         (Backlog)
# - 定義 Query Planner 如何依 squad 調整：
#   - 哪些角色關係應優先查詢（衝突、感情、派系）
#   - Template Ranking 如何加權 squad-based features
# - 接到 NS-RAG-017 / NS-RAG-018 / NS-RAG-015-Impl

# CS4 — Squad → StoryEngine Glue
CS-004      Squad → StoryEngine Glue Spec                 (Backlog)
# - 定義 payload_v3.squad_context schema
# - StoryEngine 如何使用 squad_context 生出更一致、多角色互動的場景
# - PromptEngine 如何把 squad info 帶入 prompt

# CS5 — Squad Evaluator（角色一致性分析）
CS-005      Squad Evaluator Spec                          (Backlog)
# - 判斷：
#   - 角色在 squad 中是否 OOC
#   - 角色弧線與關係變化是否合理
# - 消費 Character / Squad / CITAF / StoryEngine logs

# CS6 — Squad Debug View
CS-006      Squad Debug View Spec                         (Backlog)
# - 可視化 squad：
#   - 關係網（graph）
#   - 張力強度（heatmap）
#   - 弧線進展（timeline）
#   - active CITAF（當前心理狀態）

# CS7 — Squad Memory Builder（跨章節狀態追蹤，可選）
CS-007      Squad Memory Builder Spec                     (Backlog / Optional)
# - 記錄 squad 在各章節的變化（誰加入 / 誰離隊 / 關係升級或惡化）
# - 作為 Evaluator 做長期弧線分析的基礎


# ===============================
# 🔑 Character Layer 優先建議順序（v5）
# ===============================

# 第一階：先讓角色「能變」且系統有感（Patch Flow + Glue）
1. NS-CHAR-003       Character Patch Flow v2 Implementation
2. NS-CHAR-005       RAG ingest 角色資訊加強（同步 Patch → RAG metadata）
3. （與 StoryEngine Layer 協同）實作 NS-CHAR-007 Glue → payload_v3.character_context 更新

# 第二階：補「CITAF ↔ Template / Evaluator」映射
4. NS-CHAR-008       CITAF → Template Mapping Spec
5. NS-CHAR-009       CITAF → Evaluator Signals Spec

# 第三階：UI & Author Tools + Squad 模塊啟動
6. NS-CHAR-004-Impl  Character Center UI Fixes Implementation
7. CS-001            Squad Schema Spec
8. CS-002            Squad Builder Spec

# 完成上述後，Character Layer 將具備：
# - 穩定的「角色真相」與可 Audit 的變更（Patch Flow）
# - 對 Template / Orchestrator / StoryEngine / Evaluator 的一致角色訊號（Profile + CITAF + Squad）
# - 作者可視化角色內在與人際張力的工具（Character Center / Squad Debug）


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

## Evidence Snapshot (Module 7) run 2025-12-22T02:36:42Z

### Tags (Character related)
```text
```

### Recent commits (Character keywords)
```text
```

### Guard scripts present (ns_char)
```text
```

## Evidence Snapshot (Module 7) run 2025-12-22T03:11:40Z

### Tags (Character related)
```text
```

### Recent commits (Character keywords)
```text
1:5217277 (HEAD -> main) docs(module_maps): fill Module 7 Character baseline (author backup)
```

### Guard scripts present (ns_char)
```text
```
