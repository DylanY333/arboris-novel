# Arboris‑Novel Blueprint Parity (v1.2 · v1.3)

本文件對照藍圖（v1.2 主系統、v1.3 Inspiration Hub）整理當前代碼狀態，區分 ✅ 已完成、⚠️ 部分完成、⛔ 尚未實作，方便後續排程。

## 1. 總覽

| 模組 | 後端現況 | 前端現況 | 狀態 | 備註 |
| --- | --- | --- | --- | --- |
| Resource Planner / ResourceBinder | `backend/app/api/routers/resource_binder.py`, `.../resource_binder_service.py` | `frontend/src/api/resourcePlan.ts`, `frontend/src/views/ResourcePlanner.vue` | ✅ | 支援計畫生成/讀取與缺口提醒 |
| Token Meter & Dashboard | `backend/app/api/routers/token_meter.py`, `.../token_meter_service.py` | `frontend/src/api/token.ts`, `frontend/src/views/TokenDashboard.vue` | ✅ | 具估算、記錄與摘要；尚未接入自動降級策略 |
| Model Council（三模型委員會） | `backend/app/api/routers/council.py`, `.../model_council_service.py` | `frontend/src/api/council.ts`, `frontend/src/stores/council.ts`, `frontend/src/views/CouncilPanel.vue` | ✅ | 功能依賴 `ENABLE_MODEL_COUNCIL` 開關 |
| LLM 設定 / Council Slot 控制 | `backend/app/services/llm_config_service.py` | `frontend/src/components/LLMSettings.vue`, `frontend/src/views/SettingsView.vue` | ✅ | 新增槽位別名與預設建議 |
| Prompt Management | `backend/app/api/routers/admin.py`（default/reset APIs） | `frontend/src/components/admin/PromptManagement.vue` | ✅ | 已能比對/套用 blueprint 預設 |
| Chat Assistant | `backend/app/api/routers/chat_assistant.py`, `frontend/src/views/ChatAssistant.vue` | ✅ | ✅ | 創建/查詢紀錄皆具備；待補觸發說明文件 |
| Inspiration Hub / InspirationEngine | ⛔ 無 `/api/inspiration/*` 路由 | 前端存在 `InspirationMode.vue`（暫用 Novel API） | ⚠️ | 僅 UI 原型，缺少後端引擎與 RAG |
| JSON→TOON Pipeline | 無實際轉換器 | Prompt 管理有 TOON 預覽，但 pipeline 未接入 | ⛔ | 需決定 context/resource_plan 的 A/B 方案 |

## 2. 模組詳述

### 2.1 Resource Planner / ResourceBinder  ✅
- **後端**：`backend/app/api/routers/resource_binder.py` 透過 `ResourceBinderService` 讀寫 `resource_plans`，可依專案/章節生成/查詢。
- **前端**：`frontend/src/views/ResourcePlanner.vue` 搭配 `ResourcePlanAPI` 支援生成、僅讀、缺口提示與請求稿輸出。
- **後續**：若 v1.3 要引用 Inspiration Hub 的 `creative_nodes`，需在 service 加入關聯查詢。

### 2.2 Token Meter & Dashboard  ✅
- **後端**：`/api/tokens/*`（estimate/usage/summary）已串到 `TokenMeterService`，支援成本估算、計費記錄、專案/全域預算。
- **前端**：`frontend/src/views/TokenDashboard.vue` 包含估算表單、結果卡片、使用紀錄與摘要。
- **差異**：尚未把降級策略（ctx_topK 調整、Segment Write）具體化；未實作 RAG 自動記錄點（需 writer 與 orchestrator 呼叫 `TokenAPI.recordUsage`）。

### 2.3 Model Council（三模型委員會） ✅
- **後端**：`backend/app/services/model_council_service.py` 實作預估、執行、紀錄，受 `ENABLE_MODEL_COUNCIL` 控制。
- **前端**：`frontend/src/views/CouncilPanel.vue` 連動 `useCouncilStore`，可預估 token、觸發會議、瀏覽決議。
- **LLM Config**：`backend/app/services/llm_config_service.py` 與 `frontend/src/components/LLMSettings.vue` 讓使用者為三槽位設定供應商/模型，並自動 canonical slot（策士/檢察官/商業顧問）。
- **後續**：若要開啟「自動啟用 N 次」邏輯，需在 writer/orchestrator 流程中讀取使用者設定。

### 2.4 Chat Assistant ✅
- **後端**：`backend/app/api/routers/chat_assistant.py` + service + tests（已導入）。
- **前端**：`frontend/src/views/ChatAssistant.vue` 提供意圖模板、語音輸入、歷史篩選。
- **Gap**：尚未在 Workspace/WritingDesk 中說明入口及支援的 intent，須補說明文件與 CTA（同時滿足「如何呼叫 assistant」待辦）。

### 2.5 Prompt Management ✅
- **後端**：Admin router新增 `/prompts/{id}/default`、`/reset-default`，service 會讀 blueprint 檔案並記錄新版本。
- **前端**：`PromptManagement.vue` 顯示預設檔案、差異視圖、reset 流程（含 JSON→TOON token 比對）。
- **狀態**：與藍圖要求一致，可進一步加上多語標籤或 diff 高亮（非阻塞）。

### 2.6 Inspiration Hub ⚠️
- **前端**：`frontend/src/views/InspirationMode.vue`、`ChatBubble.vue`、`ConversationInput.vue` 等提供完整 UI 流程，但目前沿用 `NovelAPI.converseConcept` / `generateBlueprint`。
- **後端**：缺少藍圖指定的 `POST /api/inspiration/generate|branch|evaluate`、`/api/creative/*` 路由、`inspiration_engine`/`creative_graph`/`idea_evaluator` 服務。
- **影響**：Inspiration Hub 無法輸出世界 seed、技能樹、creative graph，也無法被 ResourceBinder/Evaluation 消費。
- **Next**：
  1. 定義 `creative_nodes`, `creative_edges`, `idea_evaluations` schema。
  2. 實作 InspirationEngine service + router（可 stub LLM 回覆先返回靜態資料）。
  3. 更新前端 API 與 store，讓 `InspirationMode` 不再依賴 `NovelAPI`。

### 2.7 JSON→TOON Pipeline ⛔
- **現況**：Prompt 管理已有 TOON 預覽，但核心 pipeline（context packet、resource_plan、council brief）仍輸出 JSON。
- **藍圖**：建議在 ChapterContextService / ResourceBinder / Council Briefing 支援 `format=json|toon`；TokenDashboard 回報節省幅度。
- **Next**：
  1. 決定第一個 A/B 目標（建議 `resource_plan` or writer context packet）。
  2. 在 backend 增加 `toon_formatter`（Python 版或調用 Node/TS SDK），以及 `format` 選項。
  3. 在前端（ResourcePlanner/TokenDashboard）顯示 JSON vs TOON token 對比。

## 3. 建議優先順序
1. **Inspiration Hub 後端**：缺最完整功能，影響共創流程，可優先完成 schema + `/api/inspiration/*`。
2. **Chat Assistant 使用說明**：在 Workspace / WritingDesk 加入口提示，並補一頁 docs 描述 intent 與語法。
3. **JSON→TOON Pipeline A/B**：完成 formatter + 導出報表，才能量化 token 節省成效。
4. **Token Meter 自動紀錄**：在 Writer/Orchestrator pipeline 寫入 `TokenAPI.recordUsage` 以對齊成本治理藍圖。

> 後續若有新模組（例如 IdeaEvaluator 視圖、CreativeGraph 可視化）可在本文延伸欄位補 status，維持藍圖對齊。 
