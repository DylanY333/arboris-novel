# 🧱 External Memory Reconciliation — Module 8 (Worldbook) v1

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
# 🧱 Module 8 — Worldbook Layer（世界觀 / 設定中樞）
# 目標：把「武器 / 建築 / 文化 / 社會 / 歷史 / 魔法 / 地圖 / 派系」結構化，
#      並自動流入 RAG / Orchestrator / StoryEngine / Evaluator。
# 對應主軸：Data → Template → Orchestrator → StoryEngine → Evaluator
# ============================================

# ===============================
# WB1 — Worldbook Entity Model（世界真相）
# ===============================

NS-WB-001   Worldbook Entity v2 Spec                      (Done)
# - 定義四大 entity 類型：
#   - character / location / faction / item
# - 共通欄位：
#   - tags（古風 / 科幻 / 都市 / 仙俠 ...）
#   - CE signals（壓抑 / 殘酷 / 混亂 / 平和 ...）
#   - relations（belongs_to / enemy_of / allied_with / located_in ...）
#   - world_id / universe_id（世界/宇宙識別）

# 未來可能需要（選配）：
NS-WB-001-Ext Worldbook Entity v2.1 Extension Spec        (Backlog / Optional)
# - 用於加更多 type 或特殊欄位（e.g. magic_system, tech_level 等）  

# ===============================
# WB2 — Patch Flow / Editor（世界變更入口）
# ===============================

NS-WB-002       Worldbook Patch Flow v2 Spec              (Done)
# - 定義 patch envelope / schema
# - merge order: entity_base → ce_signals → relations → tags
# - validation: tag vocab / relation constraints / CE budgets
# - metadata refresh timing（RAG / payload_v3.worldbook_context）

NS-WB-002-Impl  Worldbook Patch Flow Implementation       (Backlog)
# - 實作 Patch Flow：
#   - 接收 patch Δ
#   - 套用 merge 規則
#   - 產生 audit trail（可以 rollback / history）

NS-WB-004       Worldbook Editor v1 Spec                  (Done)
# - 定義 UI/UX：
#   - 四類 entity 的列表 + 詳情視圖
#   - 欄位 surfaces（與 Entity v2 對齊）
#   - diff & optimistic save 流程
#   - Template Layer tag alignment
#   - payload_v3 preview touchpoints

NS-WB-004-Impl  Worldbook Editor v1 Implementation        (Backlog)
# - 前端實作 Editor（瀏覽 / 編輯 / Patch 提交）
# - 呼叫 NS-WB-002-Impl 作實際 patch

# 注意：
# - WB2 是「人類操作世界觀」的唯一入口，不應在別處偷偷改 world 欄位。

# ===============================
# WB3 — Worldbook × RAG / Orchestrator / StoryEngine Glue（世界應用）
# ===============================

NS-WB-003       Worldbook × RAG Integration Spec          (Done)
NS-WB-003-Impl  Worldbook × RAG Integration Impl          (Done)
# - Ingest pipeline 注入 worldbook metadata：
#   - entity_ids / tags / relations / world_id
# - Search API 增加：
#   - worldbook_filters（強約束：只取某世界/某地點/某勢力）
#   - worldbook_hints（弱引導：tie-breaker 排序參考）
# - 保證 ranking formula（NS-RAG-046）不被修改

NS-SYS-903      StoryEngine Glue Spec（含 worldbook_context） (Done)
# - payload_v3.worldbook_context schema
# - StoryEngine 如何使用 Worldbook context

# ===============================
# WB4 — Universe Packs & World Knowledge Import（世界導入）
# ===============================

NS-WB-010       World Knowledge Normalization Spec v1     (Backlog)
# - 定義如何把 raw domain data（md/json/表格）→ WorldbookEntity v2
# - 支援 type: character / location / faction / item / concept / rule
# - 定義 tags / CE signals / relations 的映射

NS-WB-010-Impl  World Knowledge Normalization Engine      (Backlog)
# - 實作 importer：
#   - e.g. /data/worlds/xianxia/, /data/worlds/scifi/
# - 跑 normalization pipeline → 寫入 WB1（Worldbook Entity v2）
# - 驗證資料品質（避免產出壞 entity）

NS-WB-011       Universe Pack Format Spec                 (Backlog)
# - 定義「完整世界」的打包格式：
#   - entities（角色 / 地點 / 勢力 / 物件）
#   - tags（風格 / 類型 /時代）
#   - initial relations
#   - world rules（例如魔法/科技/社會結構）

NS-WB-011-Impl  Universe Pack Loader                      (Backlog)
# - 實作一鍵切換世界（仙俠世界包 / 賽博朋克世界包 / 現代都市包）
# - 未來可支援 Marketplace / Mod 模式（可匯入他人世界包）

# ===============================
# 🔑 Worldbook Layer 優先建議順序（v5）
# ===============================

1. NS-WB-002-Impl   Worldbook Patch Flow Impl
2. NS-WB-004-Impl   Worldbook Editor v1 Impl
3. NS-WB-010        World Knowledge Normalization Spec
4. NS-WB-010-Impl   World Knowledge Normalization Engine
5. NS-WB-011        Universe Pack Format Spec
6. NS-WB-011-Impl   Universe Pack Loader

# 完成上述後，Worldbook Layer 將具備：
# - 一個可信、可 patch、可審計的「世界真相表」（WB1+WB2）
# - 世界觀會自動影響 RAG / Orchestrator / StoryEngine / Evaluator（WB3）
# - 可以大量 ingest 你現有的武器 / 建築 / 文化 / 社會資料（WB4）
# - 未來可以一鍵切換不同世界宇宙（Universe Packs）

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

## Evidence Snapshot (Module 8) run 2025-12-22T03:44:56Z

### Tags (Worldbook related)
```text
```

### Recent commits (Worldbook keywords)
```text
```

### Guard scripts present (ns_wb)
```text
```
