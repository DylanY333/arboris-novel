# 🧱 External Memory Reconciliation — Module 5 (Evaluator) v1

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

Source: User-provided Module 5 backup. Semantics preserved.

# ============================================
# 🧱 Module 5 — Evaluator Layer（評估 & 修訂中樞）
# 目標：把「寫作技巧＋讀者審美＋市場經驗」→ 場景打分＋修訂建議 → 回灌 Orchestrator / StoryEngine / 作者
# 對應主軸：Data → Template → Orchestrator → StoryEngine → Evaluator → 修訂
# ============================================


# ===============================
# E1 — Scene Metrics（文本層打分）
# ===============================

# 已有：Spec + Impl
NS-EVAL-001       Scene Evaluator Spec v1                   (Done)
NS-EVAL-001-Impl  Scene Evaluator v1 Implementation         (Done)
# - 五維打分：hook_strength / pacing_tightness / conflict_intensity / emotional_curve / clarity_coherence
# - Rule-based + deterministic
# - 輸出 SceneEvaluationResult 與 to_evaluator_context()，可塞入 payload_v3.evaluator_context

# 後續整合點：
# - NS-WF-004-Impl Evaluator Preview Integration（WF 模塊）
# - payload_v3.evaluator_context 持續維護為標準入口


# ===============================
# E2 — Template / Pattern Fit（模板對齊度）
# ===============================

NS-EVAL-002       Pattern Fit Scorer Spec                   (Done)
# - 定義章節 vs template 的 structural similarity（TOON）、pattern_feature overlap、semantic overlap
# - 定義權重與 penalties

NS-EVAL-002-Impl  Pattern Fit Scorer Implementation         (Backlog)
# - 依 Spec 實作 pattern fit scoring：
#   - TOON beats alignment
#   - pattern_features overlap
#   - semantic（可 rule 或 lightweight 模型）
# - EVAL-002 的輸出將被：
#   - Orchestrator v3（NS-RAG-015-Impl）用於 ranking 調整
#   - Revision Advisor（NS-EVAL-005-Impl）用於對齊度建議


# ===============================
# E3 — Pipeline Health（RAG Setting Evaluator）
# ===============================

NS-EVAL-003       RAG Setting Evaluator Spec v1             (Done)
# - 定義 golden queries
# - precision@k + confidence intervals
# - hybrid stability sweeps
# - drift detection
# - gating / reporting

NS-EVAL-003-Impl  RAG Setting Evaluator Implementation      (Backlog)
# - 實際跑 golden queries、產生 precision / stability / drift 報表
# - 用於檢查 embedding / rerank / hyperparameters 是否退化
# - 不直接作用在 StoryEngine，而是守護 RAG Pipeline 的品質


# ===============================
# E4 — Quality Predictor（LLM/ML 場景品質預測）
# ===============================

NS-EVAL-004       Scene Quality Predictor Spec              (Done)
# - input: 章節文本 + template_context + CE signals
# - feature groups: LLM embeddings / LLM critiques / CE-weighted signals
# - 定義 score formula / pipeline stages
# - output: 0–100 quality score + confidence

NS-EVAL-004-Impl  Scene Quality Predictor Implementation    (Backlog)
# - 實作 ML/LLM-based quality estimation pipeline
# - 可作為「高階品質預測」來源
# - 將來可與 Market Layer 對齊讀者實際行為


# ===============================
# E5 — Revision Advisor（修訂建議）
# ===============================

NS-EVAL-005       Revision Advisor Spec v1                  (Done)
# - 定義如何把 EVAL-001/002/004 的輸出 → 具體 rewrite 建議：
#   - hook / pacing / conflict / emotion / clarity
# - structured suggestion blocks
# - CE/TOON lineage
# - StoryEngine payload_v3 touchpoints

NS-EVAL-005-Impl  Revision Advisor Implementation           (Backlog)
# - 消費：Scene Evaluator / Pattern Fit / Quality Predictor 的輸出
# - 產生具體建議：
#   - e.g.「前 30% 補更強的鉤子」、「衝突鋪陳太平，強化對立動機對話」
# - 可輸出給：
#   - WritingDesk（建議清單）
#   - PromptEngine（生成 rewrite prompt blocks）


# ===============================
# EX — Evaluation Pipeline / Logging / Market Fit（系統級 glue）
# ===============================

NS-EVAL-010      Evaluation Pipeline Spec v1                (Backlog)
# - 定義整體 evaluation pipeline：
#   - 何時跑？（生成後 / 選擇性 / 批次）
#   - 跑哪幾個 Evaluator？（E1/E2/E4/E5 組合）
#   - 如何寫回 payload_v3 / logs / DB？
# - 明確 story_engine → evaluator → revision 的流程

NS-EVAL-011      Evaluation Logging & Dataset Builder Spec  (Backlog)
# - 定義如何持久化所有 evaluator outputs 為結構化 log
# - 未來可用於：
#   - 訓練更強的 Quality Predictor
#   - 分析長期作品品質變化
#   - Market Fit 模型原始資料

NS-EVAL-012      Market Feedback Integration Spec           (Backlog / Future)
# - 當你有平台數據時：
#   - 讀者完讀率、追更率、課金等指標
# - 把這些指標整合到 Evaluator / Predictor 的權重更新中
# - 讓系統自學「市場喜歡什麼」


# ===============================
# 🔑 Evaluator Layer 優先建議順序（v5）
# ===============================

# 已完成的基礎：
# - NS-EVAL-001 / 001-Impl → Scene 評分基礎已具備（文本層）
# - NS-EVAL-002 / 003 / 004 / 005 Spec 已齊全

# 未來實作優先建議：
1. NS-EVAL-002-Impl   Pattern Fit Scorer Implementation
2. NS-EVAL-005-Impl   Revision Advisor Implementation
3. NS-EVAL-003-Impl   RAG Setting Evaluator Implementation
4. NS-EVAL-004-Impl   Scene Quality Predictor Implementation
5. NS-EVAL-010        Evaluation Pipeline Spec v1
6. NS-EVAL-011        Evaluation Logging & Dataset Builder Spec
7. NS-EVAL-012        Market Feedback Integration Spec（有平台數據時啟動）

# 完成上述後，Evaluator Layer 將具備：
# - 對單場景的全面評估能力（E1/E4）
# - 對模板對齊度的判斷能力（E2）
# - 對 RAG pipeline 的品質控制（E3）
# - 對作者的具體修訂建議（E5）
# - 對系統長期優化（EVAL-010/011/012）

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


## Evidence Snapshot (Module 5) run 2025-12-22T01:20:42Z

### Tags (Evaluator related)
```text
NS-EVAL-003-Impl-v4
NS-EVAL-004-Delta-Algorithm-v1-Fix2
NS-EVAL-004-Delta-IO-v1
NS-EVAL-004-Delta-Weights-v1
NS-EVAL-004-Impl-v1
```

### Recent commits (Evaluator keywords)
```text
20:d9f998c (tag: NS-EVAL-004-Impl-v1) eval: NS-EVAL-004 scene_quality_predictor v1 (SSOT-aligned) + guard v1
21:d06c6ec (NS-EVAL-003-Delta-ImplPaths-v1) chore(release): add freeze worklog + hard-checks before append
22:247db8b (tag: NS-EVAL-004-Delta-Algorithm-v1-Fix2) spec(eval): freeze EVAL-004 algorithm SSOT v1 + guard
23:58a2927 (tag: NS-EVAL-004-Delta-Weights-v1) spec(eval): freeze EVAL-004 weights SSOT v1
24:09ce888 (tag: NS-EVAL-004-Delta-IO-v1) spec(eval): freeze EVAL-004 IO SSOT v1
27:bccc204 (tag: NS-EVAL-003-Impl-v4) eval: NS-EVAL-003 rag_setting_evaluator v1 (SSOT-aligned) + guard v4
28:4914a5c (task/NS-EVAL-005-Impl-v1) spec(eval): add Pattern Fit Scorer weights SSOT v1
29:9785eca ops(guards): add script-only evidence runner for NS-EVAL-002-Impl-v1
```

### Guard scripts present (ns_eval_*)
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

## Evidence Snapshot (Module 5) run 2025-12-22T01:27:24Z

### Tags (Evaluator related)
```text
NS-EVAL-003-Impl-v4
NS-EVAL-004-Delta-Algorithm-v1-Fix2
NS-EVAL-004-Delta-IO-v1
NS-EVAL-004-Delta-Weights-v1
NS-EVAL-004-Impl-v1
```

### Recent commits (Evaluator keywords)
```text
21:d9f998c (tag: NS-EVAL-004-Impl-v1) eval: NS-EVAL-004 scene_quality_predictor v1 (SSOT-aligned) + guard v1
22:d06c6ec (NS-EVAL-003-Delta-ImplPaths-v1) chore(release): add freeze worklog + hard-checks before append
23:247db8b (tag: NS-EVAL-004-Delta-Algorithm-v1-Fix2) spec(eval): freeze EVAL-004 algorithm SSOT v1 + guard
24:58a2927 (tag: NS-EVAL-004-Delta-Weights-v1) spec(eval): freeze EVAL-004 weights SSOT v1
25:09ce888 (tag: NS-EVAL-004-Delta-IO-v1) spec(eval): freeze EVAL-004 IO SSOT v1
28:bccc204 (tag: NS-EVAL-003-Impl-v4) eval: NS-EVAL-003 rag_setting_evaluator v1 (SSOT-aligned) + guard v4
29:4914a5c (task/NS-EVAL-005-Impl-v1) spec(eval): add Pattern Fit Scorer weights SSOT v1
30:9785eca ops(guards): add script-only evidence runner for NS-EVAL-002-Impl-v1
```

### Guard scripts present (ns_eval_*)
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
