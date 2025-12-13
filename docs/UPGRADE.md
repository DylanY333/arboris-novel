# 升級指引（v1.2 Core）

本文件列出從 v1.1 升級到 v1.2 時需要執行的資料庫與設定步驟，避免後端/前端不一致。

## 1. 資料庫遷移

1) 確認新增表已建立（MySQL/SQLite 均需）：
   - `token_usage`
   - `council_logs`
   - `persona_states`
   - `resource_plans`（若早期未建）
   - v1.3/1.4 相關：`creative_nodes`、`creative_edges`、`idea_evaluations`

2) 若使用 Alembic，請新增 `schema_migrate_v12` 版本並執行：
   ```bash
   alembic upgrade head
   ```
   若使用手動腳本，請套用 `backend/db/schema.sql` 中對應區段。

## 2. 環境變數

- `ENABLE_TOKEN_METER=true`：啟用 Token 計量與成本治理。
- `ENABLE_MODEL_COUNCIL=true`：啟用三模型委員會。
- `ENABLE_RESOURCE_BINDER=true`：啟用資源綁定與 ResourcePlan API。
- `TOKEN_METER_RATES`：確認定價表已配置（provider/model -> prompt/completion/context）。
- `CONTEXT_PACKET_FORMAT`、`COUNCIL_BRIEFING_FORMAT`：可選 `json`/`toon`，需與前端一致。

## 3. 後端檢查清單

- API 路由：`/api/tokens/*`、`/api/council/*`、`/api/orchestrator/run` 已掛載。
- Service：TokenMeter/ModelCouncil/ResourceBinder/Orchestrator 已注入 Session 與權限檢查。
- 背景任務：batch_job_manager 支援新 job 類型（novel_analysis/shadow_test）。

## 4. 前端檢查清單

- 新頁面：`TokenDashboard.vue`、`CouncilPanel.vue`、`ResourcePlanner.vue` 可載入並透過 Pinia store 發送請求。
- 路由需 `requiresAuth`，API client 對應後端路由。

## 5. 驗證

1) 啟動後執行後端測試（至少 token_meter、model_council、resource_binder）。  
2) 前端手動驗證 TokenDashboard 與 CouncilPanel 能顯示/記錄資料。  
3) 確認 `/health` 正常，並檢查日誌中是否有 schema 缺失或權限錯誤。

