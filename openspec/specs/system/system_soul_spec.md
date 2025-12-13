# System Soul Specification v1
Novel System · OpenSpec System Layer Specification

本文件定義 Novel System 的「系統靈魂」：使命鏈路、物理邊界、五層主軸，以及素材對齊原則。  
此為架構層最高約束，所有新模組與 Roadmap 決策 MUST 參照本文件。

---

## Cross-Spec Compliance
- 本文件為 `openspec/specs/system/cross_spec_governance_spec.md` Unified Upstream Contract 的 Soul 構面，提供使命鏈路、層級邊界、五層主軸與 roadmap guardrails，作為決策/評估的上游來源。
- 任一下游 spec 在使用 Soul 層訊號（目標、guardrails、layer 歸屬）時 MUST 參照 cross_spec_governance_spec.md 的 canonical references 與命名規則。

## ADDED Requirements

### Requirement: Soul-Purpose-Chain
Novel System MUST 以「資料 → 模板 → 場景取材 → 決策 → 評估 → 回饋」形成封閉循環，確保產出可持續迭代。  
各層行為需以 OpenSpec 模組落地：資料層由 RAG / DBQA / Worldbook 提供素材，模板層由 Template Library 主導，場景取材由 Pattern Miner / Scene Beat Extractor 等模組提供，決策與生成由 StoryEngine / Workflow Glue 負責，評估與回饋由 Evaluator / QA / Revision Advisor 負責。

#### Scenario: Mission-Chain-Executes
- GIVEN 角色資料、世界觀、舊章節已被 Ingest 並可被檢索
- WHEN Template Layer 為當前章節選定模板，Orchestrator 拉取相關場景素材，StoryEngine 生成草稿
- THEN Evaluator MUST 回寫質量評估與修訂建議
- AND 回饋 MUST 使下一輪模板與取材決策可更新（迭代而非一次性生成）

---

### Requirement: Soul-Boundaries
系統 MUST 在四個物理問題上維持明確邊界：  
1) **Ingest**：哪些外部資料可進入素材庫；  
2) **Extract**：哪些訊號允許從素材庫被拉出（檢索、分段、特徵）；  
3) **Orchestrate**：哪一層負責排程、路由、模板選擇（不得讓 StoryEngine 直接繞過）；  
4) **Evaluate**：哪些評估指標、誰寫回修訂意見；不得跳過評估階段直接發布。

#### Scenario: Boundary-Guards
- GIVEN 新增一個「人物年表」資料集
- WHEN 該資料被 ingest 時，系統 MUST 經 ingest pipeline 審核來源、格式與分段策略
- AND WHEN StoryEngine 需要資訊時，MUST 透過 Extract + Orchestrate 層檢索，不能直接讀原始檔
- THEN 生成結果 MUST 經 Evaluator 層評分與建議，否則視為違反系統邊界

---

### Requirement: Soul-FiveLayers
系統 MUST 保持五層主軸分工且可追溯：
- **Data Layer**：收集、分段、索引（RAG / DBQA / Worldbook）。  
- **Template Layer**：模板庫、模板選擇與約束（Template Library & Builder）。  
- **Orchestration Layer**：場景任務編排、素材取樣、決策路由（Orchestrator v3、Template Layer Glue）。  
- **StoryEngine Layer**：最終生成與草稿修訂（StoryEngine、Storyengine Glue）。  
- **Evaluator Layer**：自動/半自動評估、Revision Advisor、Pattern Fit Scorer。

#### Scenario: Layer-Traceability
- GIVEN 某章節出現設定錯誤
- WHEN 查詢生成流程
- THEN 系統 MUST 能回溯：使用了哪些 Data 分段、哪個 Template、哪條 Orchestration 決策、哪個 StoryEngine prompt、哪組 Evaluator 評分
- AND 每層責任 MUST 清晰可分，避免跨層耦合造成不可回溯

---

### Requirement: Soul-Material-Alignment
所有素材與提示 MUST 按層歸位：  
- **提示詞**：若為生成行為（角色口吻、敘事格式），屬 StoryEngine；若為模板選擇參數，屬 Template Layer；若為檢索增益提示，屬 Orchestration。  
- **世界觀 / 設定檔**：歸 Data Layer（Worldbook / RAG 索引）；經剪裁後才可進入 Template Layer 或 StoryEngine prompt。  
- **拆書 / 節奏規則 / 衝突模式**：屬 Template Layer（作為模板或約束），並由 Orchestration 觸發使用。

#### Scenario: Material-Sorting
- GIVEN 團隊新增一組「戰鬥描寫筆觸提示」
- WHEN 導入系統
- THEN 該提示 MUST 被註記為 StoryEngine 層素材，禁止直接寫入 Orchestration 的 routing 參數
- AND 若該提示演變成模板約束，MUST 先登錄 Template Library，再由 Orchestration 調用

---

### Requirement: Soul-Roadmap-Guardrails
未來新增模組 MUST 符合以下原則：  
1) 新模組需明確對應五層之一，避免跨層混合；  
2) 若需橫切多層（例如質量度量服務），MUST 定義清楚的 API 邊界與寫回管道；  
3) 任何繞過評估或 Orchestration 的捷徑均視為違規；  
4) Roadmap 任務需標註其所屬層與對應 OpenSpec，缺乏層歸屬的任務不得開始。

#### Scenario: New-Module-Intake
- GIVEN 需求提出「場景記憶壓縮服務」
- WHEN Architect 評估後將其納入 Roadmap
- THEN 任務卡 MUST 指定其為 Orchestration 層子模組（或 Data 層預處理），定義輸入/輸出與 Evaluator 回寫方式
- AND Reviewer MUST 以本 System Soul Spec 作為審核基準，拒絕無層歸屬的提案

---

### Requirement: Soul-Compliance-Declaration
所有下游 Spec MUST 以一致格式宣告其 System Soul 對齊，涵蓋層歸屬、使命鏈路角色與約束。Spec 作者 MUST 嵌入符合標準模板的「Spec Compliance Block」，並保持內容與實際行為同步更新。

#### Scenario: Template-Spec-Declares-Compliance
- GIVEN 一個針對 Template 層的新模組 Spec
- WHEN 該 Spec 撰寫完成
- THEN 它 MUST 包含 Spec Compliance Block，層標註為 `Template`，並在 `soul_pipeline_role` 描述其如何經由 data → template → orchestration/selection → decision → evaluation → revision 的流程提供輸出

#### Scenario: Missing-Compliance-Block-Is-Noncompliant
- GIVEN 任一引用 System Soul 能力的下游 Spec
- WHEN 該文件缺少符合模板的 Spec Compliance Block
- THEN 該 Spec MUST 被標記為不合規，直到補齊層歸屬、輸入/輸出與 soul_pipeline_role 描述

---

## System Soul Compliance Rules
以下規則適用於所有新增或調整的下游 Spec：
- MUST 明確宣告所屬 System Soul 層，僅可選擇：Data、Template、Orchestrator、Decision、Eval、Revision。
- MUST 描述該模組如何參與 Soul pipeline（data → template → orchestration/selection → decision → evaluation → revision），並指出與上下游的邊界。
- MUST 在文件內嵌入符合標準格式的 Spec Compliance Block；缺漏視為不合規。
- SHOULD 逐步回補既有 Spec 的 Compliance Block，使其與實際行為與約束同步。
- Compliance Block MUST 隨 Spec 行為更新而維持一致。

### Spec Compliance Template (copy/paste)
以下欄位標示 REQUIRED / OPTIONAL，供各 Spec 直接複製使用：

```yaml
spec_compliance:
  layer: ["Template"] # REQUIRED: one or more of [Data, Template, Orchestrator, Decision, Eval, Revision]
  inputs:             # REQUIRED: what this Spec/module consumes
    - "ingested_scene_beats"
  outputs:            # REQUIRED: what this Spec/module produces
    - "ranked_templates"
  soul_pipeline_role: "Describes how this module fits data → template → orchestration/selection → decision → evaluation → revision" # REQUIRED
  constraints:        # REQUIRED: key invariants/guardrails tied to System Soul
    - "Evaluator feedback must be recorded before template promotion"
  optional_notes:     # OPTIONAL: extra context or links (delete if unused)
    - "Reference to orchestration playbook section 3.2"
```

---

# END OF FILE
