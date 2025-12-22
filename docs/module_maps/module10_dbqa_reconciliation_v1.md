# 🧱 External Memory Reconciliation — Module 10 (DBQA Layer) v1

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
# 🧱 Module 10 — DBQA Layer（資料層防爆與健康監控）
# 目標：將 config → init → admin → boot → smoke → CI 變成「全自動、可觀測、可阻擋爆炸」的安全管線
# 對應主軸：Data → Template → Orchestrator → StoryEngine → Evaluator
# ============================================

# ===============================
# DB1 — Config & Init QA（DBQA Pipeline 的起點）
# ===============================

NS-QA-DB-001       DB Config + Init QA Harness v1              (Done)
# - 檢查 DB_PROVIDER / MYSQL_* / DATABASE_URL 的優先序
# - 缺參數立即 fail-fast（不 silent fallback）
# - SQLite / MySQL URI 組裝完整測試
# - 與 openspec/specs/qa/spec.md 對齊

# 補強（未必需要新 ID，只需維護）
NS-QA-DB-001-SYNC  Config Spec ↔ Init Behavior Sync Task       (Ongoing / Process)
# - 每次 DB config 行為調整時更新 Spec / 測試
# - 保持 DB 行為“可預測＋不容許曖昧”

# ===============================
# DB2 — Admin / Privilege / Schema Safety（權限與安全）
# ===============================

NS-QA-DB-001-B     Admin Credential Edge Cases Tests           (Done)
# - 模擬 admin 密碼錯（1045）
# - 模擬 admin 無權限（1044）
# - 確保 fail-fast、不進半初始化狀態、錯誤訊息乾淨
# - 引擎釋放、不多次重試

# 建議補 Spec（可選）
NS-QA-DB-002       Privilege & Credential Safety Spec          (Backlog / Optional)
# - 定義 admin user 行為（只在 credentials 完整時才 auto-create DB）
# - 定義 init 分支行為表
# - 作為 NS-QA-DB-001-B 的「總 Spec」

# ===============================
# DB3 — Boot / Smoke / Healthcheck（App 層 QA）
# ===============================

NS-QA-DB-001-A      Smoke Test /api/health                     (Done)
# - 強制 SQLite 模式啟動 app → hit /api/health
# - 確保 config/init/boot 全鏈路可運作
# - 任何爆點在 smoke 階段會 reveal

# 補強（無需新增任務）
NS-QA-DB-001-A-SYNC Smoke Coverage Sync Task                   (Ongoing)
# - 隨健康 API schema 變動更新 smoke 測試

# ===============================
# DB4 — CI / Coverage / Drift / Integration
# ===============================

NS-QA-DB-001-C     CI Matrix（sqlite-only + mysql-mocked）     (Done)
# - 新增 workflow：dbqa.yml
# - matrix: SQLite / MySQL-mocked
# - Python 3.11 + pytest-cov + coverage ≥ 85%

NS-QA-DB-001-D     Full Pipeline Integration Spec              (Done)
# - 定義 config→init→admin→boot→smoke→CI 的全鏈路 Spec
# - 定義 fail-fast 時間節點
# - 定義 stage-to-test mapping
# - 定義 CI artifacts（報告格式）

NS-QA-DB-003       DB Drift Detector Spec                      (Backlog)
# - 用於檢查：
#   1. schema drift
#   2. migration version drift
#   3. DB provider drift（SQLite ↔ MySQL）
# - 配合 Template / Orchestrator / StoryEngine 的長期演進

NS-QA-DB-004       Multi-DB Health Matrix Spec                 (Backlog)
# - 當引入更多 DB（Postgres 或多 Region）時，定義 multi-provider test matrix
# - 確保這條 pipeline 可擴展到更多 providers

# ===============================
# 🔑 DBQA Layer 優先建議順序（v5）
# ===============================

# ⭐ 第一階：穩定現有的「防爆鏈路」
1. Keep NS-QA-DB-001(-A/-B/-C/-D) 完全與 Spec 同步（SYCN 任務）
2. 確保 Config / Init / Admin / Boot / Smoke / CI 的代碼變更都更新測試

# ⭐ 第二階：若需要擴展 → 新增 Spec
3. NS-QA-DB-002   Privilege & Credential Safety Spec
4. NS-QA-DB-003   DB Drift Detector Spec

# ⭐ 第三階：真正擴充到多 DB 或大型部署時
5. NS-QA-DB-004   Multi-DB Health Matrix Spec

# 完成上述後，DBQA Layer 將具備：
# - 業界級防爆能力（config / init / admin / boot）
# - 健全 CI Pipeline（sqlite-only + mysql-mocked + coverage gate）
# - 明確的整合 Spec（Integration）
# - 未來可無縫擴展到更多 DB providers（Postgres / PlanetScale / TiDB 等）
# - 可長期追蹤 DB schema / provider 演進的 drift 分析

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


## Evidence Snapshot (Module 10) run 2025-12-22T05:07:39Z

### Tags (DBQA related)
```text
```

### Recent commits (DBQA keywords)
```text
```

### Guard scripts present (ns_qa_db)
```text
```
