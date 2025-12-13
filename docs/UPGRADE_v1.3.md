# Arboris v1.3 升級說明（Inspiration Hub）

## 1. 資料庫變更

| 模組 | 內容 | 位置 |
| --- | --- | --- |
| CreativeGraph | 新增 `creative_nodes`, `creative_edges`, `idea_evaluations` 表 | `backend/scripts/migrate_v13.py` |
| ResourcePlan | `resource_plans` 新增 `creative_refs_json` 欄位 | 同上 |

- 執行 `python backend/scripts/migrate_v13.py` 可建立新表與欄位。  
  - 回滾：`python backend/scripts/migrate_v13.py --rollback`（SQLite 不支援自動刪欄，需手動處理）。

## 2. 後端

- Creative / Inspiration 服務已存在：`creative_service.py`、`inspiration_service.py`。  
- 路由：`/api/creative/*`、`/api/inspiration/*`。

## 3. 前端

- Inspiration 模式（`frontend/src/views/InspirationMode.vue`）與相關 store/api 已在 v1.3 基礎版本提供。

## 4. 驗證

1. 先執行 migrate_v13，啟動 API。  
2. 前端進入 Inspiration 模式，生成草案並採納到資源庫，`resource_plans.creative_refs_json` 可看到創意引用。  
3. 如需回滾，先停機再執行 rollback（MySQL 可完整回滾；SQLite 欄位需手動處理）。
