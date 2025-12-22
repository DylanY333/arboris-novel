# 🧱 External Memory Reconciliation — Module 11 (Multi-Chat Layer) v1

This document reconciles:
1) Authoritative baseline (user backup) — SOURCE OF TRUTH for intended plan
# ============================================
# 🧱 Module 11 — Multi-Chat Layer（開發 / 治理中樞）
# 目標：將 Architect / Builder / Reviewer / PM 四角色的協作
#      變成「可 Spec、可自動化、可追蹤、可持續進化」的開發 OS
# ============================================

# Multi-Chat 是整個系統的「治理層」，確保：
# - 任務不混線
# - Builder 操作可控且不越界
# - Reviewer 審查一致且標準化
# - PM 可追蹤、可預測整體開發狀態
# - 所有任務都能對齊 System Soul（資料→模板→取材→決策→評估→修訂）


# ===============================
# MC1 — Roles & Protocol（角色協議）
# ===============================

NS-SYS-900         Multi-Chat Protocol v1                       (Done)
# - 定義 Architect / Builder / Reviewer / PM 行為準則
# - 定義任務生命週期：TaskCard → Builder Output → Review → PM Summary
# - 定義 Multi-Chat 限制、防止越界（如：Architect 禁止寫 Code）

# 下一階（將你現行擴充套件正式寫進 Spec）
NS-SYS-900-v2      Multi-Chat Protocol v2                       (Backlog)
# - 納入：
#   - Reviewer Ultimate v5（完整審查行為規範）
#   - Reviewer 擴充套件（DIFF / QA / SPEC / SAFETY / TASKCARD Packs）
#   - Builder TaskCard A/B/C/D/E 標準
#   - PM Automation（任務快照、日報、週報）
# - 轉為 OpSpec 正式治理文件


# ===============================
# MC2 — Task Artifacts（任務文檔資產 Schema 化）
# ===============================

# 既有（但未 Spec 化）
# - Task Card（A/B/C/D/E）
# - Task Summary（PM 用）
# - OpenSpec Change Packs（proposal / tasks / spec delta）
# - Memory Map / 任務清單快照

# 建議新增（正式 Spec 化）
NS-SYS-910         Task Artifact Schema Spec v1                 (Backlog)
# - 定義 TaskCard schema：
#     A=Goal / B=Context / C=Implementation / D=Acceptance / E=Notes
# - 定義 TaskSummary schema（status / file changes / test commands）
# - 定義 ChangeSpec schema（openspec/changes/... 的格式）
# - 定義 Snapshot schema（任務清單快照 + Memory Map）
# - 目的：
#   - 讓 PM / Reviewer / CI / bots 可 parse
#   - 讓 multi-chat 系統完全標準化

# （可選，可與前端工具整合）
NS-SYS-910-Tool    Task Artifact Auto-Parser Tool               (Backlog / Optional)
# - 將 Chat 輸出的任務卡自動抽取為 JSON / YAML
# - 可作為 PM Dashboard 或 CI 的輸入


# ===============================
# MC3 — Automation & CI Integration（任務 ↔ 測試 ↔ CI）
# ===============================

# 現狀：
# - DBQA（NS-QA-DB-001-C）已建立跨 DB 的 CI Matrix
# - 各模塊有 pytest，部分手動 mapping

# 未來讓 Task ID → 自動對應 CI Jobs
NS-SYS-911         Task-to-CI Mapping Spec v1                  (Backlog)
# - 定義 Task ID pattern → CI Job 的 mapping，例如：
#     NS-RAG-* → pytest backend/tests/test_rag_*
#     NS-SE-* → pytest backend/tests/story_engine/*
#     NS-QA-DB-* → run dbqa.yml
#     NS-PE-* → run prompt tests
# - 讓 PR 標題（含 Task ID）能自動觸發對應測試
# - 避免全倉庫掃描，提升效率與可維護性

NS-SYS-911-Impl    Task-to-CI Mapping Engine                   (Backlog)
# - 實作：GitHub Actions / GitLab Pipeline 調度
# - 分析 PR 內容 → 啟動對應 test suites
# - 整合 coverage /報表 → 回寫 PR 註解


# ===============================
# MC4 — Knowledge Governance（System Soul / OpenSpec / Roadmap 對齊）
# ===============================

# 既有：
# - System Soul Spec（NS-SYS-905 equivalent）
# - Memory Map（v4.3.4 / v4.3.7）
# - 各模塊 OpenSpec（RAG / SE / CHAR / WB / EVAL / QA）
# - 任務清單快照

# 新增（極重要的治理工具）
NS-SYS-920         System Soul & Roadmap Consistency Checker Spec  (Backlog)
# - 定義 rule：
#   - 每個新任務 MUST 掛在五層主軸之一：
#       Data / Template / Orchestrator / StoryEngine / Evaluator（+ Market optional）
#   - 每個新 OpenSpec MUST 注記所在模塊與用途
#   - Memory Map MUST 跟 Roadmap 任務同步
# - 用於檢查「遊魂任務」「偏離靈魂主軸的 Spec」「未連到 pipeline」之類的結構性風險

NS-SYS-920-Impl    Consistency Checker CLI Tool                 (Backlog / Optional)
# - novel lint-spec
# - 檢查：
#    - 所有 Task ID →
#        有無 Module / 主軸對應？
#        有無 Spec？
#    - 所有 Spec →
#        是否引用正確的模塊？
#    - Roadmap →
#        是否有 dangling 任務無法歸類？
# - 作為 Architect 的自動 QA 工具，使 Roadmap 永不腐敗


# ===============================
# 🔑 Multi-Chat Layer 優先建議順序（v5）
# ===============================

# ⭐ 第一線（治理標準 → Spec 化）
1. NS-SYS-910      Task Artifact Schema Spec v1
2. NS-SYS-911      Task-to-CI Mapping Spec v1

# ⭐ 第二線（系統自我治理 → 防腐必備）
3. NS-SYS-920      System Soul & Roadmap Consistency Checker Spec

# ⭐ 第三線（可選擴充）
4. NS-SYS-900-v2   Multi-Chat Protocol v2（加入你現有的 Reviewer/PM Flow）
5. NS-SYS-910-Tool Task Artifact Auto-Parser Tool
6. NS-SYS-911-Impl CI Mapping Engine
7. NS-SYS-920-Impl Soul Consistency Checker CLI

# 完成上述後，Multi-Chat Layer 將具備：
# - 全面的角色協議（Architect / Builder / Reviewer / PM）
# - 標準化的任務文件格式（TaskCard / Summary / Spec Delta / Snapshot）
# - CI 與任務生命週期的自動連動（Task ID → Test Suite）
# - Roadmap / Memory Map / System Soul 的長期一致性
# - Novel System 完整的「開發 OS」基礎能力

---
## Evidence Snapshot (Module 11) run 2025-12-22T05:48:30Z

### Tags (NS-SYS related)
```text
```

### Recent commits (Multi-Chat / governance keywords)
```text
2:e6d2670 docs(module_maps): add Module 10 DBQA reconciliation v1 + snapshot appender
3:4301415 docs(module_maps): add Module 9 Debug reconciliation v1 + snapshot appender
4:50fbd49 docs(module_maps): add Module 8 Worldbook reconciliation v1 + snapshot appender
5:1fe5a5e docs(module_maps): append Module 7 repo evidence snapshot
6:5217277 docs(module_maps): fill Module 7 Character baseline (author backup)
7:b19c698 docs(module_maps): append Module 7 repo evidence snapshot
8:6010670 docs(module_maps): repair Module 3 snapshots (v2 authoritative block)
9:05a5499 docs(module_maps): append Module 3 repo evidence snapshot (script-only)
10:9eda275 docs(module_maps): append Module 4 repo evidence snapshot (script-only)
11:9be784c docs(module_maps): append Module 5 evaluator evidence snapshot
12:79f21eb docs(module_maps): append Module 5 repo evidence snapshot
13:07d1488 docs(module_maps): add Module 5 Evaluator reconciliation v1 + snapshot appender
15:bc7cd2d docs(module_maps): append Module 1 v3 evidence snapshot (repair notice; fences fixed)
16:c97d873 docs(module_maps): append Module 1 repo evidence snapshot
18:d3baef5 docs(module_maps): add Module 1 Data reconciliation v1 + snapshot appender
19:55c5d59 docs(module_maps): append Module 2+3 repo evidence snapshots
21:51c8b51 docs(module_maps): add Module 2 Template reconciliation v1 (baseline + status table)
22:bd6d46f docs(module_maps): add Module 2 Template reconciliation v1 (baseline + repo snapshot)
23:94e5276 docs(module_maps): append Module 3 orchestrator repo evidence snapshot v1
25:440ac30 docs(module_maps): add Module 3 Orchestrator reconciliation v1 (baseline + repo snapshot)
26:17458ab docs(module_maps): append Module 4 evidence snapshot v1 (tags/commits/guards)
27:ca54f66 docs(module_maps): add Module 4 StoryEngine reconciliation v1 (baseline + repo snapshot)
28:cd4674a docs(module_maps): reconcile Module 6 PromptEngine v1 with repo evidence snapshot
29:66a3c6a docs(module_maps): add Module 6 PromptEngine reconciliation v1
30:2e2f381 docs(module_maps): add Module 5 Evaluator external memory reconciliation v1
37:05abb0c chore(release): add freeze_task.sh (script-only finalization)
38:94bf113 docs(contract): enforce freeze_task as the only release mechanism
44:9b63e42 docs(contract): add three roles contract v1 (script-only governance)
```

### Guard scripts present (ns_sys)
```text
```

### Contract docs present (docs/contract)
```text
total 8
drwxr-xr-x@  3 dylanyeh  staff   96 Dec 21 16:24 .
drwxr-xr-x@ 30 dylanyeh  staff  960 Dec 21 22:52 ..
-rw-r--r--@  1 dylanyeh  staff  113 Dec 20 23:57 release.md
```

## Evidence Snapshot (Module 11) run 2025-12-22T06:09:09Z

### Tags (NS-SYS related)
```text
```

### Recent commits (Multi-Chat / governance keywords)
```text
1:e2eafb7 (HEAD -> main) docs(module_maps): add Module 11 Multi-Chat reconciliation v1 + snapshot appender
2:e6d2670 docs(module_maps): add Module 10 DBQA reconciliation v1 + snapshot appender
3:4301415 docs(module_maps): add Module 9 Debug reconciliation v1 + snapshot appender
4:50fbd49 docs(module_maps): add Module 8 Worldbook reconciliation v1 + snapshot appender
5:1fe5a5e docs(module_maps): append Module 7 repo evidence snapshot
6:5217277 docs(module_maps): fill Module 7 Character baseline (author backup)
7:b19c698 docs(module_maps): append Module 7 repo evidence snapshot
8:6010670 docs(module_maps): repair Module 3 snapshots (v2 authoritative block)
9:05a5499 docs(module_maps): append Module 3 repo evidence snapshot (script-only)
10:9eda275 docs(module_maps): append Module 4 repo evidence snapshot (script-only)
11:9be784c docs(module_maps): append Module 5 evaluator evidence snapshot
12:79f21eb docs(module_maps): append Module 5 repo evidence snapshot
13:07d1488 docs(module_maps): add Module 5 Evaluator reconciliation v1 + snapshot appender
15:bc7cd2d docs(module_maps): append Module 1 v3 evidence snapshot (repair notice; fences fixed)
16:c97d873 docs(module_maps): append Module 1 repo evidence snapshot
18:d3baef5 docs(module_maps): add Module 1 Data reconciliation v1 + snapshot appender
19:55c5d59 docs(module_maps): append Module 2+3 repo evidence snapshots
21:51c8b51 docs(module_maps): add Module 2 Template reconciliation v1 (baseline + status table)
22:bd6d46f docs(module_maps): add Module 2 Template reconciliation v1 (baseline + repo snapshot)
23:94e5276 docs(module_maps): append Module 3 orchestrator repo evidence snapshot v1
25:440ac30 docs(module_maps): add Module 3 Orchestrator reconciliation v1 (baseline + repo snapshot)
26:17458ab docs(module_maps): append Module 4 evidence snapshot v1 (tags/commits/guards)
27:ca54f66 docs(module_maps): add Module 4 StoryEngine reconciliation v1 (baseline + repo snapshot)
28:cd4674a docs(module_maps): reconcile Module 6 PromptEngine v1 with repo evidence snapshot
29:66a3c6a docs(module_maps): add Module 6 PromptEngine reconciliation v1
30:2e2f381 docs(module_maps): add Module 5 Evaluator external memory reconciliation v1
37:05abb0c chore(release): add freeze_task.sh (script-only finalization)
38:94bf113 docs(contract): enforce freeze_task as the only release mechanism
44:9b63e42 docs(contract): add three roles contract v1 (script-only governance)
```

### Guard scripts present (ns_sys)
```text
```

### Contract docs present (docs/contract)
```text
total 8
drwxr-xr-x@  3 dylanyeh  staff   96 Dec 21 16:24 .
drwxr-xr-x@ 30 dylanyeh  staff  960 Dec 21 22:52 ..
-rw-r--r--@  1 dylanyeh  staff  113 Dec 20 23:57 release.md
```
