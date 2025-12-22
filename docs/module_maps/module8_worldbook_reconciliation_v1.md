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
NS-WB-001-Ext Worldbook Entity v2.1 Extension Spec        (Backlog / Optional)

# ===============================
# WB2 — Patch Flow / Editor（世界變更入口）
# ===============================

NS-WB-002       Worldbook Patch Flow v2 Spec              (Done)
NS-WB-002-Impl  Worldbook Patch Flow Implementation       (Backlog)

NS-WB-004       Worldbook Editor v1 Spec                  (Done)
NS-WB-004-Impl  Worldbook Editor v1 Implementation        (Backlog)

# ===============================
# WB3 — Worldbook × RAG / Orchestrator / StoryEngine Glue（世界應用）
# ===============================

NS-WB-003       Worldbook × RAG Integration Spec          (Done)
NS-WB-003-Impl  Worldbook × RAG Integration Impl          (Done)

NS-SYS-903      StoryEngine Glue Spec（含 worldbook_context） (Done)

# ===============================
# WB4 — Universe Packs & World Knowledge Import（世界導入）
# ===============================

NS-WB-010       World Knowledge Normalization Spec v1     (Backlog)
NS-WB-010-Impl  World Knowledge Normalization Engine      (Backlog)

NS-WB-011       Universe Pack Format Spec                 (Backlog)
NS-WB-011-Impl  Universe Pack Loader                      (Backlog)

# ===============================
# 🔑 Worldbook Layer 優先建議順序（v5）
# ===============================

1. NS-WB-002-Impl
2. NS-WB-004-Impl
3. NS-WB-010
4. NS-WB-010-Impl
5. NS-WB-011
6. NS-WB-011-Impl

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
