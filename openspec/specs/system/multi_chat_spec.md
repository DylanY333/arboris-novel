# Multi-Chat Development Protocol v1  
Novel System · OpenSpec System Layer Specification

本文件定義 Novel System 的正式開發流程，採用 **4-Chat 架構（Architect / Builder / PM / Reviewer）**  
以解決大型 AI 專案在 ChatGPT 上的三大根本問題：

- 記憶不中斷  
- 任務不混線  
- 上下文不爆炸  

此 Multi-Chat Protocol 是 Novel System 的 **系統級 OpenSpec 模組**，  
所有 NS-XXX 任務 MUST 遵守本規格。

---

# 1. 系統目標（System Goals）

### Requirement: MultiChat-System-Goals  
Novel System 的開發流程 MUST 透過 Multi-Chat Protocol 達成：

1. 支援大量並行任務（3～8 Builder Chat 同時進行）。  
2. 不因 ChatGPT Context Window 限制造成記憶錯誤或任務混線。  
3. Builder Chat MUST 嚴格執行 Architect 設計，不得偏離。  
4. PM Chat MUST 能完整追蹤 Roadmap 任務進度。  
5. Reviewer Chat MUST 能審核 Builder Chat 工作成果。  
6. 全部行為 MUST 可回溯、可重現、可審計。  

#### Scenario: Parallel-Task-Execution
- GIVEN 同時啟動 NS-RAG-013 / NS-QA-DB-001 / NS-RAG-040 三個 Builder Chat  
- WHEN 每個 Builder Chat 完成後輸出 Task Summary  
- THEN PM Chat MUST 能整合所有 Summary  
- AND Architect Chat MUST 不需要記住所有低層細節  
- AND 系統整體 MUST 保持正確，不會混亂或爆上下文。

---

# 2. 角色定義（Four-Chat Architecture）

---

# 2.1 Architect Chat（規劃中樞）

### Requirement: Architect-Role  
Architect Chat MUST：

1. 管理與維護《Novel System Roadmap v4》。  
2. 維護與更新所有 OpenSpec（project / rag / story_engine / character / prompt_engine / qa / system）。  
3. 整合 context-engineering-intro + TOON。  
4. 規劃 Template Layer、Evaluator Layer、Workflow Glue。  
5. 產生 Builder Chat 專用的 **五段式任務卡（A/B/C/D/E）**。  
6. 在每一次任務請求時 MUST 同時生出 **三份可並行任務卡**（除非任務有衝突）。  
7. 不得撰寫程式碼或提供修補 diff。  
8. MUST 保持上下文輕量，避免爆 context。  

#### Scenario: Architect-Generates-TaskCards  
- GIVEN 使用者要求新任務  
- WHEN Architect 分析 Roadmap 與 OpenSpec  
- THEN Architect MUST 自動產生至少三份非阻塞任務卡。

---

# 2.2 Builder Chat（實作單元）

### Requirement: Builder-Role  
Builder Chat MUST：

1. 僅執行單一任務卡（A/B/C/D/E）。  
2. 不得擴大工作範圍（No Scope Creep）。  
3. 執行：  
   - 建檔、調整程式碼  
   - 新增測試  
   - 修改 API schema  
   - 更新文件  
4. 任務結束 MUST 輸出 **Task Summary**。  
5. 不保存任務規劃（避免上下文膨脹）。  

#### Scenario: Builder-Isolated-Run  
- GIVEN 任務卡已貼入 Builder Chat  
- WHEN Builder 修改程式  
- THEN 只有該 Chat Context 成長，不影響 Architect / PM / Reviewer Chats。

---

# 2.3 PM Chat（任務進度中心）

### Requirement: PM-Role  
PM Chat MUST：

1. 維護任務看板（Backlog / Ready / Doing / Review / Done / Blocked）。  
2. 儲存所有 Task Summary（不可儲存程式碼）。  
3. 產生每日／每週進度摘要（若使用者要求）。  
4. 接受 Reviewer Chat 的審查結果並更新狀態。  
5. 成為唯一的專案進度真實來源（Single Source of Truth）。  

#### Scenario: PM-Updates-Board  
- GIVEN Builder Chat 完成任務  
- WHEN Task Summary 貼入 PM Chat  
- THEN PM MUST 更新任務狀態、Last Update、Notes。

---

# 2.4 Reviewer Chat（代碼審核員）

### Requirement: Reviewer-Role  
Reviewer Chat MUST：

1. 根據 Task Summary + Diff/patch 審查 Builder 的更動。  
2. 檢查是否完全符合：  
   - 任務卡（A/B/C/D/E）  
   - OpenSpec  
   - Repo 結構  
   - 範圍界限  
3. 不得修改任何檔案。  
4. MUST 輸出：  
   - ✔ 通過 或 ✖ 不通過  
   - 符合點  
   - 不符合點  
   - 必須回修  
   - 是否可交付 PM  

#### Scenario: Reviewer-Approves  
- GIVEN Builder 完成 NS-RAG-013  
- WHEN Reviewer 審查更動  
- THEN Reviewer MUST 標示「Pass/Fail」並說明理由。

---

# 3. Context Engineering Rules（上下文控制）

## 3.1 Architect Context Rules

### Requirement: Architect-Keep-Light  
Architect Chat MUST NOT：

- 承載大量程式碼  
- 接收長 diff  
- 保存測試 logs  
- 儲存多任務同時 Context  

Architect Chat MUST 只保存：  
Roadmap、OpenSpec、任務卡。

---

## 3.2 Builder Context Rules

### Requirement: Builder-Scope  
Builder Chat MUST：

- 僅包含單一任務  
- 可以保存該任務的程式碼 / diff  
- 完成後自然終止  

Builder Chat MUST NOT：

- 承載其他任務資訊  
- 編輯非任務卡範圍的檔案

---

## 3.3 PM Context Rules

### Requirement: PM-Lightweight  
PM Chat MUST：

- 僅保存 Task Summary、任務看板、簡要 Notes  
- 不保存大段 code  
- 保持 context 輕量、長期有效  

---

## 3.4 Reviewer Context Rules

### Requirement: Reviewer-No-Code  
Reviewer Chat MUST NOT：

- 自行修改程式碼  
- 產生 code/diff  
- 解決 conflict  

Reviewer Chat MUST 僅審查，不實作。

---

# 4. 任務資料三件套（Metadata Triplet）

### Requirement: Task-Metadata-Triplet  
每個任務 MUST 具有以下三種資料：

1. **Blueprint Context**（Architect）  
   - Roadmap + OpenSpec 之上提供任務背景。

2. **Task Card（A/B/C/D/E）**（Architect → Builder）  
   - 單一任務規格的唯一真實來源。

3. **Task Summary**（Builder → PM → Reviewer）  
   - 描述完成情況、修改檔案、測試狀態。

#### Scenario: Task-Lifecycle  
- Architect 產生任務卡  
- Builder 實作並提交 Task Summary  
- Reviewer 審查  
- PM 更新狀態  

---

# 5. Multi-Chat Pipeline（官方開發工作流）

### Requirement: MultiChat-Pipeline  
完整流程 MUST：

1. Architect：產生三份 Builder 任務卡。  
2. 使用者：為每份任務卡開 Builder Chat。  
3. Builder：執行後產生 Task Summary。  
4. Reviewer：審查 Task Summary + diff。  
5. PM：更新任務看板。  
6. Architect：根據最新看板規劃下一波任務。  

#### Scenario: Full-MultiChat-Run  
此 Pipeline MUST 能支援同時 3～8 任務並行，而不互相干擾。

---

# 6. 與 Roadmap / OpenSpec 的整合

### Requirement: MultiChat-Roadmap-Alignment  
本 Protocol MUST 成為以下模組的通用規範：

- RAG 系列（NS-RAG-001 ~ 050）  
- StoryEngine 系列（NS-SE-001 ~ 050）  
- Character 系列  
- PromptEngine 系列  
- QA 系列（包含 NS-QA-DB 系列）  
- System 系列（如 Multi-Chat、Template Layer、CE、TOON）

---

# 7. Extendability（可擴展性）

### Requirement: MultiChat-Extendable  
本 Protocol MUST 可支援：

- 自動任務排程  
- Auto TaskCard Builder  
- Auto Reviewer  
- CI 驅動 Reviewer 行為  
- 任務依賴圖  
- 多專案多人協作環境  

本文件僅定義 Novel System v1.1 所需的最小標準。

---

# END OF FILE
