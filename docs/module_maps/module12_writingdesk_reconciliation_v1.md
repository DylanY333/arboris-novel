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

NS-UX-001    WritingDesk Workspace Spec v1                 (Backlog)
NS-UX-001-Impl WritingDesk Workspace Implementation v1     (Backlog)

# ===============================
# WD2 — Scenario & Scene Flow（NS-WF-001 為核心）
# ===============================

NS-WF-001    Author Scenario Flow Spec v1                  (Done)
NS-UX-002    Scene Workspace Spec v1                       (Backlog)
NS-UX-002-Impl Scene Workspace Implementation v1           (Backlog)

# ===============================
# WD3 — Assist Panel（Templates / RAG / Evaluator / Revision）
# ===============================

NS-WF-004        Evaluator Preview Flow Spec               (Done)
NS-WF-004-Impl   Evaluator Preview UI/Backend Integration  (Backlog)
NS-UX-003        Assist Panel Spec（Template/RAG/Eval/Revision） (Backlog)
NS-UX-003-Impl   Assist Panel Implementation v1            (Backlog)

# ===============================
# WD4 — Context & Debug Views（Inspector / Diff / Story-level 理解）
# ===============================

NS-SE-004       Context Inspector v1                       (Done)
NS-SE-006       Story Debug Panel v2                       (Doing)
NS-SE-007       Payload Diff v2                            (Done)
NS-SE-008       StoryEngine Debug Glue Spec                (Done)
NS-SE-008-Impl  StoryEngine Debug Glue Implementation      (Backlog)
NS-UX-004       WritingDesk Debug View Spec                (Backlog)
NS-UX-004-Impl  WritingDesk Debug View Implementation      (Backlog)

# ===============================
# 🔑 WritingDesk Layer 優先建議順序（v5）
# ===============================

1. NS-UX-002         Scene Workspace Spec v1
2. NS-UX-002-Impl    Scene Workspace Implementation v1
3. NS-UX-003         Assist Panel Spec
4. NS-UX-003-Impl    Assist Panel Implementation v1
5. NS-WF-004-Impl    Evaluator Preview UI/Backend Integration
6. NS-UX-001         WritingDesk Workspace Spec v1
7. NS-UX-001-Impl    Workspace Implementation v1
8. NS-SE-008-Impl    StoryEngine Debug Glue Implementation
9. NS-UX-004         WritingDesk Debug View Spec
10. NS-UX-004-Impl   WritingDesk Debug View Implementation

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
