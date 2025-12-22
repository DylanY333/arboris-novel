# 🧱 External Memory Reconciliation — Module 1 (Data Layer) v1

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
# 🧱 Module 1 — Data Layer / Ingest / Worldbook / DBQA
# 目標：穩定 ingest + 結構化 + 檢索 1 萬本小說＋世界觀知識＋作者筆記
# ============================================

# ===============================
# D1 — Core RAG 基礎（RAG v2.x + Debug）
# ===============================

# RAG v2.x Core
NS-RAG-001  EmbeddingService v2                         (Done)
NS-RAG-002  VectorStoreService v2                       (Done)
NS-RAG-003  RagEngineService v2                         (Done)
NS-RAG-004  IngestPipeline v2                           (Done)
NS-RAG-010  Multi-project Partition                     (Done)

# RAG Debug / Trace / Ranking Surface
NS-RAG-011  Search Debug v2                             (Done)
NS-RAG-012  Trace Debug v3（core schema/engine）        (Ready)
NS-RAG-012-B Search Trace Debug v3（Rank Surface + UI） (Done)
NS-RAG-012-C Ranking Surface Analyzer Spec              (Done)
NS-RAG-012-D Ranking Surface Analyzer Implementation    (Done)

# 說明：
# - D1 的骨幹已經成熟，可以穩定支持 ingest + search + debug。
# - NS-RAG-012 仍是 Ready，後續可視需要補上更完整 trace/Explain 行為。

# ===============================
# D2 — Novel Decomposition Pipeline（拆書流水線）
# ===============================

NS-INGEST-001 Novel Decomposition Pipeline Spec v1      (Backlog)
# - 定義：raw_text → chapters → scenes → segments → pattern_payload
# - 分段規則（標點 / 空行 / 章節標題模式）
# - 避免打爛對話與小節（錯誤 segmentation 防護）

NS-INGEST-002 Novel Decomp Engine v1 Implementation     (Backlog)
# - 輸入：檔案路徑 / 原始文字
# - 輸出：結構化 JSON（chapter/scene/segment + metadata）

NS-INGEST-003 Decomp → RAG Ingest Adapter               (Backlog)
# - 把 NS-INGEST-002 的 JSON 輸出轉成 NS-RAG-004 IngestPipeline v2 可吃的格式
# - 對接 Pattern Layer（NS-RAG-040/043/044）

NS-INGEST-004 Novel Decomp QA Suite v1                  (Backlog)
# - 定義 golden cases（短篇 / 長篇 / 對話密集 / 章節命名混亂）
# - 測試 segmentation 是否符合 Spec
# - 避免 1 萬本小說拆錯一片

# ===============================
# D3 — Worldbook / Character 知識注入
# ===============================

NS-WB-001   Worldbook Entity v2 Spec                    (Done)
NS-WB-002   Worldbook Patch Flow Spec v2                (Done)
NS-WB-003   Worldbook × RAG Integration Spec            (Done)
NS-WB-004   Worldbook Editor v1 Spec                    (Done)

NS-WB-003-Impl Worldbook × RAG Integration Impl         (Done)
# - Ingest pipeline 注入 worldbook metadata
# - Search API worldbook_filters / worldbook_hints
# - ranking formula 不變

NS-WB-010   World Knowledge Normalization Spec v1       (Backlog)
# - 定義：raw domain text → WorldbookEntity v2
# - 專門吃「武器/建築/文化/社會/宗教/派系/魔法/歷史」等資料

NS-WB-010-Impl World Knowledge Normalization Engine     (Backlog)
# - 將現有世界觀資料（JSON / Markdown / 表格）→ 轉為 WorldbookEntity，入庫
# - 支援批量導入與基本校驗

NS-WB-011   Universe Pack Format Spec                   (Backlog)
# - 定義「一個完整世界」的打包格式（entities / tags / relations / rules）

NS-WB-011-Impl Universe Pack Loader                     (Backlog)
# - 實作一鍵切換世界設定（仙俠 / 科幻 / 現代 / 奇幻）

NS-CHAR-005 RAG ingest 角色資訊強化                     (Backlog)
# - 將角色 ID / CITAF tags / story_signals 注入 RAG metadata
# - 讓 Orchestrator / Pattern Layer 能直接用角色訊號取材

# ===============================
# D4 — DBQA Pipeline（Config→Init→Admin→Boot→CI）
# ===============================

NS-QA-DB-001   DB Config + Init QA Harness v1           (Done)
NS-QA-DB-001-A Smoke Test /api/health                   (Done)
NS-QA-DB-001-B Admin Credential Edge Cases Tests        (Done)
NS-QA-DB-001-C CI Matrix（sqlite-only + mysql-mocked）  (Done)
NS-QA-DB-001-D Full Pipeline Integration Spec           (Done)

NS-QA-DB-002   DB Drift Detector Spec                   (Backlog)
NS-QA-DB-003   Multi-DB Health Matrix Spec             (Backlog)

# ===============================
# 🔑 Data Layer 優先建議順序（v5）
# ===============================
# 1. NS-INGEST-001  Novel Decomposition Pipeline Spec v1
# 2. NS-INGEST-002  Novel Decomp Engine v1 Impl
# 3. NS-INGEST-003  Decomp→RAG Adapter
# 4. NS-INGEST-004  Decomp QA Suite
# 5. NS-WB-010      World Knowledge Normalization Spec
# 6. NS-WB-010-Impl World Knowledge Normalization Engine

# 做完上述，Data 層即可穩定吃進：
# 1 萬本拆書資料 + 世界觀素材 + 作者筆記，
# 並提供乾淨的 pattern_payload / worldbook_context 給 Template Layer 使用。

# ===============================
# 🔑 Data Layer 優先順序（v5）
# ===============================
# 1. NS-INGEST-001  Spec
# 2. NS-INGEST-002  Impl
# 3. NS-INGEST-003  Adapter
# 4. NS-INGEST-004  QA Suite
# 5. NS-WB-010      Spec
# 6. NS-WB-010-Impl Impl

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


## Evidence Snapshot (Module 1) run 2025-12-21T17:00:47Z

### Tags (Data layer related)
```text
```

### Recent commits (Data layer keywords)
```text
```

### Guard scripts present (ns_rag/ns_ingest/ns_wb/ns_qa_db)
```text
```

## Evidence Snapshot (Module 1) v2 run 2025-12-21T17:14:05Z

### Tags (Data layer related)
```text
```

### Recent commits (Data layer keywords)
```text
```

### Guard scripts present (ns_rag/ns_ingest/ns_wb/ns_qa_db)
```text
```

## Evidence Snapshot (Module 1) v2 run 2025-12-21T17:20:59Z

### Tags (Data layer related)
```text
```

### Recent commits (Data layer keywords)
```text
```

### Guard scripts present (ns_rag/ns_ingest/ns_wb/ns_qa_db)
```text
```

## Evidence Snapshot (Module 1) v3 run 2025-12-21T17:25:26Z

> REPAIR NOTICE: Prior snapshots may contain malformed fences due to earlier snapshot script bugs.
> Those older blocks are preserved (append-only policy) but MUST be treated as non-authoritative.
> Use v3 and later blocks only.

### Tags (Data layer related)
```text
```

### Recent commits (Data layer keywords)
```text
```

### Guard scripts present (ns_rag/ns_ingest/ns_wb/ns_qa_db)
```text
```

## Evidence Snapshot (Module 1) v2 run 2025-12-21T17:34:58Z

### Tags (Data layer related)
```text
```

### Recent commits (Data layer keywords)
```text
```

### Guard scripts present (ns_rag/ns_ingest/ns_wb/ns_qa_db)
```text
```
