# Arboris v1.2 升級說明（Phase 1）

本文件總結 v1.2 Phase 1 需要完成的數據庫 / 後端 / 前端變動，便於更新與回滾。

## 1. 資料庫變更

| 模組 | 內容 | 位置 |
| --- | --- | --- |
| ResourceBinder | 新增 `resource_plans` 表，存放 cast/locations/props/rules/quotes JSON，含缺口證據 | `backend/scripts/migrate_v12.py` |
| TokenMeter | 新增 `token_usage` 表，記錄 provider/model/token 數與成本 | 同上 |
| ModelCouncil | 新增 `council_logs` 表，保存議題、briefing、審議結果、成本 | 同上 |
| Writer Persona | 新增 `persona_states` 表，存放章節/專案的 writer 參數快照 | 同上 |

- 執行 `backend/scripts/migrate_v12.py` 可在當前連線資料庫自動建立新表。  
  - `python backend/scripts/migrate_v12.py`：建立缺失表  
  - `python backend/scripts/migrate_v12.py --rollback`：移除 `resource_plans`, `token_usage`, `council_logs`, `persona_states`

## 2. 後端服務與 API

| 模組 | 說明 | API |
| --- | --- | --- |
| ResourceBinderService | 根據專案已綁定的角色/世界/道具生成 `resource_plan.json`，並在缺口時輸出請求 | `POST /api/resource-binder/plan`（生成）、`GET /api/resource-binder/plan`（讀取） |
| TokenMeterService | 提供估算/記帳/彙總功能。支援 Provider 單價配置與預算預警。 | `POST /api/tokens/estimate`、`POST /api/tokens/usage`、`GET /api/tokens/usage`、`GET /api/tokens/summary` |

整合點：
- `NovelImportService`：在成功上傳並關聯專案後自動嘗試生成全局 Resource Plan（可回滾至 v1.1 行為，flag 控制）。
- `LLMService`：在 `get_llm_response` 成功後於背景估算 Token 並記帳，可接受 `project_id/chapter_id/meter_metadata`。

## 3. 前端與路由

| 視圖 | 描述 |
| --- | --- |
| `ResourcePlanner.vue` | 可輸入專案/章節 ID，一鍵生成/查看 Resource Plan，顯示缺口與 request.md |
| `TokenDashboard.vue` | 集成 Token 估算、成本概覽、使用記錄。支援估算後直接記帳。 |

導航補充：
- Workspace 新增「Resource Planner」「Token Dashboard」卡片。
- Vue Router 新增 `resource-planner`、`token-dashboard` 路由（守衛沿用 requiresAuth）。

Pinia Store / API：
- `stores/resourcePlan.ts` + `api/resourcePlan.ts`
- `stores/tokenMeter.ts` + `api/token.ts`

## 4. Feature Flag 與環境變數

`backend/env.example` 已新增：

```dotenv
ENABLE_RESOURCE_BINDER=false
ENABLE_TOKEN_METER=false
TOKEN_METER_CURRENCY=USD
TOKEN_METER_PROJECT_BUDGET=
TOKEN_METER_MONTHLY_BUDGET=
TOKEN_METER_WARN_THRESHOLD=0.8
TOKEN_METER_CRITICAL_THRESHOLD=0.95
# TOKEN_METER_PROVIDER_RATES={"openai/gpt-4o-mini":{"prompt":0.00015,"completion":0.0006,"context":128000}}
```

- 關閉 flag 時，對應 API 會回傳 `503 Service Unavailable`，並保持 v1.1 行為。
- TokenMeter flag 關閉時仍可試算（`enabled=false`），但無法記帳或查詢歷史。

## 5. 測試與驗證

新增單元測試：
- `test_resource_binder_service.py`：檢查生成/復用邏輯與 flag。
- `test_token_meter_service.py`：估算、記帳與 flag 行為。

建議驗證流程：
1. `backend/scripts/migrate_v12.py` 建表後，啟動 API，透過 `/api/resource-binder/plan` 驗證 200/503 行為。
2. 前端進入 `Resource Planner` 產生計畫，缺口時確認 UI 呈現。
3. `Token Dashboard` 估算＋記帳後，後端 `token_usage` 表應新增紀錄，summary/usage API 可返回結果。

回滾方式：
- 若需退回 v1.1，先停機 → `python backend/scripts/migrate_v12.py --rollback` → unset feature flag → 重啟。
