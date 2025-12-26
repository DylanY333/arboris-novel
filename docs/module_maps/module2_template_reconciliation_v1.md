# 🧱 External Memory Reconciliation — Module 2 (Template Layer) v1

This document reconciles:
1) Authoritative Baseline (user backup) — preserved as-is
2) Repo-Verified Reality (evidence snapshot: tags/guards/commits)
3) Reconciled Status Table (Final)

Rules:
- Baseline is authoritative for intent and planning.
- Repo evidence (tag + guard + freeze log) is authoritative for "Final: Done".
- If repo evidence contradicts baseline status, Final status must follow repo evidence.
- This file is v1; if structure changes, create v2 (do not rewrite v1).

---

## 1) Authoritative Baseline (User Backup)

### T1 — Pattern Inputs（Pattern 層輸入）
# 來源：Novel Decomposition Pipeline → pattern_payload
# pattern_payload（概念）：{
#   scene_type_guess: str,
#   beats: [...],
#   conflict_signals: [...],
#   pattern_features: [...],
#   source_refs: [...]
# }

NS-RAG-040   Pattern Miner Spec v1                        (Done)
NS-RAG-043   Scene Beat Extractor Spec                    (Done)
NS-RAG-043-Impl Scene Beat Extractor Implementation       (Doing)
NS-RAG-044   Conflict Pattern Detector Spec               (Done)
NS-RAG-044-B Conflict Ruleset Library Spec（rules/weights）(Done)
NS-RAG-044-C Conflict→Template Ranking Rules Spec         (Done)

# 說明：
# - T1 完成後即能穩定輸出 pattern_payload，作為 Template Builder v2 的輸入。

### T2 — Template Builder v2
# Phase 1 Spec（已完成）
NS-RAG-041   Template Library Builder Spec（Phase 1）      (Done)
NS-RAG-045   Template Library Builder v2 Spec（CE+TOON）   (Done)

# Builder v2 Implementation（核心待做）
NS-RAG-045-Impl Template Library Builder v2 Implementation (Backlog)
# 內容：
# - 讀取 Pattern 層輸出（040/043/044/044-B）
# - 讀取 Writing Knowledge Library（NS-SYS-906）
# - 組合出 SceneTemplate，例如：
#   {
#     "template_id": "...",
#     "scene_type": "...",
#     "beats": [...],
#     "emotional_valence": "...",
#     "pattern_features": [...],
#     "conflict_features": [...],
#     "quality_score": null,
#     "source_refs": [...]
#   }
# - 寫入 Template Library（DB + 索引），供 Orchestrator / SE / EVAL 使用

# Template Lifecycle & Versioning（新任務）
NS-RAG-047   Template Lifecycle & Versioning Spec         (Backlog)
# - 定義模板如何新增 / 更新 / 捨棄 / 標記為「爆款 / 冷門 / 污染」
# - 為未來 Market Layer 舖路（根據表現做模板升降級）

NS-RAG-047-Impl Template Lifecycle & Versioning Impl      (Backlog)
# - 實作：過期模板清理 / 模板重建 / 標記「污染模板」等行為

### T3 — Template Ranking
NS-RAG-044-C Conflict→Template Ranking Spec               (Done)
NS-RAG-046   Template Ranking & Quality Scoring Impl      (Done)
# - conflict-based scoring
# - CE/TOON alignment
# - pattern coverage
# - penalties（低衝突降級）
# - multi-objective final score + subscores + trace
# 下一步由 Debug / Orchestrator 使用 Ranking trace（NS-RAG-012 系列）

### T4 — Writing Knowledge Library
NS-SYS-906   Writing Knowledge Library Spec v1            (Backlog)
# - 定義 schema + storage：
#   - pattern_features（套路特徵）
#   - writing_moves（具體寫作操作，如「先埋伏筆後反轉」）
#   - slot 定義（可插角色 / 世界觀 / 場景）
#   - 用途標籤（Outline / Chapter / Revision / Eval / Debug）
# - 定義與 Template Builder v2 / Evaluator 的 mapping 方式

NS-SYS-906-Impl Writing Knowledge Library Importer v1     (Backlog)
# - 將 220 提示詞 + author notes 手動整理後，一次 import 進系統
# - 格式：JSON / 表格皆可，目標是形成統一 Knowledge DB

# （可選）寫作知識 → Evaluator 信號 Spec
NS-EVAL-006  Writing Knowledge → Evaluator Signals Spec   (Backlog / Optional)
# - 把 knowledge library 條目明確映射到 Evaluator 的 signal
# - 例如哪些技巧對 hook_strength / pacing_tightness 有正向或負向影響

Priority (Baseline v5):
1. NS-RAG-045-Impl   Template Builder v2 Implementation
2. NS-SYS-906        Writing Knowledge Library Spec v1
3. NS-SYS-906-Impl   Writing Knowledge Library Importer v1
4. NS-RAG-047        Template Lifecycle & Versioning Spec
5. NS-RAG-047-Impl   Template Lifecycle & Versioning Impl
6. （需要進階評估時）NS-EVAL-006 Writing Knowledge → Evaluator Signals Spec

# 完成上述，Template Layer 將具備：
# - 從 pattern_payload → SceneTemplate 的穩定產線
# - 以寫作知識庫為後盾的 Template 內容品質
# - 搭配 Ranking（046）與 Orchestrator v3，成為完整的「套路引擎」。

---

## 2) Repo-Verified Reality (Evidence Snapshot)

This section is append-only. To refresh snapshot, re-run commands and append a new block.

### 2A) Tags
Run:
- git tag --list "NS-RAG-*" | sort
- git tag --list "NS-SYS-*" | sort
- git tag --list "NS-EVAL-006*" | sort

### 2B) Guard scripts
Run:
- find scripts/guards -maxdepth 1 -type f -name "ns_rag_*" -print | sort || true
- find scripts/guards -maxdepth 1 -type f -name "ns_sys_*" -print | sort || true
- find scripts/guards -maxdepth 1 -type f -name "ns_eval_006*" -print | sort || true

### 2C) Commits (keyword scan)
Run:
- git --no-pager log --oneline --decorate -n 400 | rg -n "NS-RAG-|NS-SYS-906|Template Builder|template_ranking|pattern_miner|beat_extractor|conflict" || true

---

## 3) Reconciled Status Table (Final)

Evidence policy for "Final":
- Final=Done requires (tag on main) AND (guard script exists & passes).
- If only commits exist (no tag/guard), Final must remain TBD/Backlog (commit-only evidence).

Legend:
- Baseline: from user backup
- Repo: {tag/guard/commit-only/none}
- Final: Done / Doing / Backlog / Optional / Infra-only / TBD

| Track | Task | Baseline | Repo Evidence | Final |
|------:|------|----------|--------------|-------|
| T1 | NS-RAG-040 | Done | TBD | TBD |
| T1 | NS-RAG-043 | Done | TBD | TBD |
| T1 | NS-RAG-043-Impl | Doing | TBD | TBD |
| T1 | NS-RAG-044 | Done | TBD | TBD |
| T1 | NS-RAG-044-B | Done | TBD | TBD |
| T1 | NS-RAG-044-C | Done | TBD | TBD |
| T2 | NS-RAG-041 | Done | TBD | TBD |
| T2 | NS-RAG-045 | Done | TBD | TBD |
| T2 | NS-RAG-045-Impl | Backlog | TBD | Backlog |
| T2 | NS-RAG-047 | Backlog | TBD | Backlog |
| T2 | NS-RAG-047-Impl | Backlog | TBD | Backlog |
| T3 | NS-RAG-046 | Done | TBD | Infra-only |
| T4 | NS-SYS-906 | Backlog | TBD | Backlog |
| T4 | NS-SYS-906-Impl | Backlog | TBD | Backlog |
| T4 | NS-EVAL-006 | Backlog/Optional | TBD | Optional |

Notes:
- "Infra-only" is used for cross-layer infrastructure (e.g., ranking) that supports Template Layer but is not itself a Template Library Builder.
- Promote any Final status only after tag+guard evidence exists.


## 2A) Evidence Snapshot: tags (run 2025-12-21T16:45:01Z)
```text
```

## 2B) Evidence Snapshot: recent commits (run 2025-12-21T16:45:01Z)
```text
2:51c8b51 docs(module_maps): add Module 2 Template reconciliation v1 (baseline + status table)
3:bd6d46f docs(module_maps): add Module 2 Template reconciliation v1 (baseline + repo snapshot)
21:4914a5c (task/NS-EVAL-005-Impl-v1) spec(eval): add Pattern Fit Scorer weights SSOT v1
23:e17edf1 spec(eval): add Pattern Fit Scorer outputs SSOT v1
24:6ef9023 spec(eval): add Pattern Fit Scorer inputs SSOT v1
```

## 2C) Evidence Snapshot: available guard scripts (run 2025-12-21T16:45:01Z)
```text
```

---

## Note: Decomp Template Pack v1 (Asset-phase only)
- Path: knowledge/decomp_template_pack_v1.json
- Packs: structure / conflict / character
- Constraint: Asset-phase only; MUST NOT be called by WritingDesk runtime
