# 🧱 External Memory Reconciliation — Module 6 (PromptEngine) v1

This document is an external memory reconciliation artifact for Module 6.
It merges:
1) User-maintained Module 6 backup (authoritative baseline)
2) Repo-verified reality (tags / guards / commits) — to be filled by evidence
3) PM / Architect corrections discovered during execution — to be filled by evidence

Rules:
- This file preserves baseline semantics.
- Corrections MUST be backed by repo evidence (tag/guard/commit) before upgrading status.
- If reality changes, create module6_promptengine_reconciliation_v2.md (do not rewrite v1).

---

## 1) Authoritative Baseline (User Backup)

# ============================================
# 🧱 Module 6 — PromptEngine Layer（從 payload_v3 → LLM 的語言編排器）
# 目標：把「payload_v3 + Writing Knowledge Library + Evaluator signals」
#     轉成最適合 LLM 的 multi-block prompt（可控、可版本化、可 Debug）
# 對應主軸：Data → Template → Orchestrator → StoryEngine → PromptEngine → Evaluator
# ============================================


# ===============================
# P1 — Prompt Registry（Prompt Library）
# ===============================

# 現有任務（初版／概念存在）
NS-PE-001          Prompt Registry（220 prompts 模組化）       (Done)
# - 但缺正式 Spec，缺 schema / family / slots / version 定義

# 正式 Spec（新增）
NS-PE-001-Spec     Prompt Registry Spec v1                  (Backlog)
# - 定義：
#   - prompt_id
#   - family（outline/chapter/rewrite/eval/debug/...）
#   - input_slots（template_context / worldbook_context / evaluator_context ...）
#   - output expectations（LLM 回應格式 / block 型式）
#   - version tags（v1/v2/v3）
# - 與 Writing Knowledge Library（NS-SYS-906）結構保持對齊

# 未來可能需要 Import / Migration：
NS-PE-001-Import   Prompt Registry Importer（從 220 套提示詞） (Backlog)
# - 將 220 prompts 標準化成 Spec v1 定義的 schema
# - 與 NS-SYS-906-Impl 協作（Writing Knowledge Library Importer）


# ===============================
# P2 — Param Resolver（Prompt Slot Injection）
# ===============================

NS-PE-002          Prompt Param Resolver v1                 (Done)
# - 已具備基本槽位注入能力（payload_v3.x → prompt slots）

NS-PE-002-Spec     Param Resolver Spec v1                  (Backlog)
# - 補上缺失的 OpenSpec：
#   - required vs optional slots
#   - fallback / default 行為
#   - multi-block prompt injection 邏輯
#   - 長度限制、over-injection、無資料欄位的保護
#   - error semantics（resolver 錯誤該如何回傳）


# ===============================
# P3 — Prompt Orchestrator（Prompt 組裝與選擇邏輯）
# ===============================

# 缺的最重要核心 Spec（新增）
NS-PE-010          StoryEngine Prompt Orchestration Spec    (Backlog)
# - 定義：
#   1. Outline / Draft / Rewrite / Eval 等 workflow stages 使用哪些 prompt families
#   2. payload_v3 欄位如何映射到 prompt blocks（template/worldbook/orchestrator/evaluator）
#   3. Writing Knowledge Library（NS-SYS-906）如何被整合（pattern_features / writing_moves）
#   4. Evaluator（hook/pacing/conflict/emotion/clarity）如何影響 prompt 組裝
#   5. Prompt versioning（配合 NS-PE-003）

NS-PE-010-Impl     StoryEngine Prompt Orchestrator v1       (Backlog)
# - 實作 Spec：
#   - consume payload_v3 → blocks[]
#   - 整合：Template / Worldbook / Orchestrator / Evaluator / Knowledge Library
#   - 多階段 prompt（system / planning / instruction / context blocks）


# ===============================
# P4 — Prompt Debug / Versioning / Safety
# ===============================

NS-PE-003          Prompt Versioning                        (Backlog)
# - LLM prompt 每一次迭代 MUST 有版本
# - StoryEngine MUST 記錄「本次生成使用的 prompt_version set」

NS-PE-004          Prompt Debug View（UI / Debug 面板）      (Backlog)
# - UI 顯示：
#   - payload_v3
#   - 最終 prompt text（完整序列）
#   - 使用的 prompt blocks + 版本
#   - 哪些 WritingKnowledgeLibrary 條目被引用
#   - 哪些 Evaluator signals 被導入 prompt
# - 用來 debug「為什麼模型這次寫成這樣？」

# （Optional）PromptSafety（可後續補）
NS-PE-005          Prompt Safety Boundary Spec              (Backlog / Optional)
# - 防 prompt 泄漏、結構破壞、惡意注入等
# - 將安全規則內置於 orchestrator / resolver 階段


# ===============================
# 🔑 PromptEngine Layer 優先建議順序（v5）
# ===============================

# 第一線（影響 StoryEngine 生成品質最大）
1. NS-PE-010          StoryEngine Prompt Orchestration Spec  
2. NS-PE-010-Impl     Prompt Orchestrator v1  

# 第二線（補齊 PromptEngine 可維護性）
3. NS-PE-001-Spec     Prompt Registry Spec v1  
4. NS-PE-002-Spec     Param Resolver Spec v1  

# 第三線（觀測性＋品質控制）
5. NS-PE-003          Prompt Versioning  
6. NS-PE-004          Prompt Debug View  

# 第四線（與 Writing Knowledge Library 打通）
7. NS-PE-001-Import   Prompt Registry Importer（220 prompts normalization）

# 完成上述後，PromptEngine Layer 將具備：
# - 可機器管控的 prompt blocks
# - 可追蹤的 prompt versions
# - 可插拔的預設套路（Knowledge Library）
# - 完整的 payload_v3 → prompt orchestration pipeline
# - 可對應 Evaluator（EVAL-001/002/004/005）動態調整生成品質

---

## 2) Repo-Verified Reality (Corrections from Evidence)

Status: PARTIALLY RECONCILED (evidence incomplete)

Evidence snapshot (from main, 2025-12-21):
- Tags (NS-PE-*): NONE
- Guard scripts (scripts/guards/ns_pe_*): NONE
- Commits mentioning PromptEngine/NS-PE:
  - dddf8cf docs: finalize SSOT for NS-PE-GOLDEN-001 (PromptEngine Golden v1)

Implication:
- Baseline tasks (NS-PE-001 / NS-PE-002 / NS-PE-010 etc.) cannot be promoted/demoted using repo evidence yet (no tags/guards found).
- Repo shows an additional task not present in baseline: NS-PE-GOLDEN-001.
  This is "commit-only evidence" until a tag + guard entrypoint exists.


When reconciling, only promote a task status if BOTH are true:
- A tag exists on main (e.g., NS-PE-XXX-Impl-vY)
- A guard script exists and passes on main (script-only evidence)

Evidence collection commands (run on main):
- git tag --list "NS-PE-*"
- git log --oneline --decorate -n 200 | rg -n "NS-PE-|PromptEngine|prompt_engine"
- find scripts/guards -maxdepth 1 -type f -name "ns_pe_*" -print
- (Optional) bash scripts/guards/<guard>.sh; echo "exit=$?"

Corrections to record here:
- Promote baseline Done/Backlog only if proven by the above evidence.

---

## 3) Reconciled Status Table (SSOT after evidence)

| Track | Task | Baseline | Repo | Final |
|------|------|----------|------|-------|
| P1 | NS-PE-001 | Done | TBD | TBD |
| P1 | NS-PE-001-Spec | Backlog | TBD | TBD |
| P1 | NS-PE-001-Import | Backlog | TBD | TBD |
| P2 | NS-PE-002 | Done | TBD | TBD |
| P2 | NS-PE-002-Spec | Backlog | TBD | TBD |
| P3 | NS-PE-010 | Backlog | TBD | TBD |
| P3 | NS-PE-010-Impl | Backlog | TBD | TBD |
| P4 | NS-PE-003 | Backlog | TBD | TBD |
| P4 | NS-PE-004 | Backlog | TBD | TBD |
| P4 | NS-PE-005 | Backlog/Optional | TBD | TBD |
| Extra | NS-PE-GOLDEN-001 | (not in baseline) | commit dddf8cf | TBD (needs tag+guard) |

---

## 4) Notes / Constraints Learned During Execution (Process Corrections)

- Script-only evidence is mandatory (repo-local .sh + exit code).
- Freeze/merge must follow scripts/release/freeze_task.sh (no manual freeze steps).
- Module Task Map policy is mandatory before starting new module work.
- Hot Core SSOT v1 + guard added under TaskID NS-PE-010-Delta-HotCore-SSOT-v1 (see docs/contract/hot_core_policy_v1.md and scripts/guards/ns_pe_010_delta_hotcore_ssot_v1_run_all.sh); Hot Core index path locked to knowledge_hot_core/knowledge_index.json.

## Evidence Snapshot (Module 6) run 2025-12-24T11:07:57Z

### Tags (PromptEngine related)
```text
NS-PE-909-Delta-E2E-Dependencies-v1
NS-PE-910-Impl-SnapshotRenderer-v1
NS-PE-911-E2E-FullLoop-v1
```

### Recent commits (PromptEngine keywords)
```text
1:127dcc6 (HEAD -> main) chore(release): add Module 6 PromptEngine snapshot appender
6:5033011 (tag: NS-PE-911-E2E-FullLoop-v1) chore(worklog): record freeze NS-PE-911-E2E-FullLoop-v1
7:d4b8615 impl(prompt_engine): freeze NS-PE-911 E2E FullLoop v1
26:73defed (tag: NS-PE-910-Impl-SnapshotRenderer-v1) prompt_engine: add snapshot-only E2E renderer v1 + tests + guard (NS-PE-910 dependency)
28:a7743a9 spec(prompt_engine): freeze Module 6 canonical paths v1 + guard
29:90d755b docs(worklog): append freeze record for NS-PE-909-Delta-E2E-Dependencies-v1
30:29e8eac (tag: NS-PE-909-Delta-E2E-Dependencies-v1) spec(prompt_engine): freeze Module 6 E2E dependencies v1 (snapshot-only) + guard
64:cd4674a docs(module_maps): reconcile Module 6 PromptEngine v1 with repo evidence snapshot
65:66a3c6a docs(module_maps): add Module 6 PromptEngine reconciliation v1
81:dddf8cf docs: finalize SSOT for NS-PE-GOLDEN-001 (PromptEngine Golden v1)
```

### Guard scripts present (ns_pe_*)
```text
scripts/guards/ns_pe_900_canonicalpaths_v1_run_all.sh
scripts/guards/ns_pe_909_delta_e2e_dependencies_v1_run_all.sh
scripts/guards/ns_pe_910_impl_snapshotrenderer_v1_run_all.sh
scripts/guards/ns_pe_911_e2e_fullloop_v1_run_all.sh
```
