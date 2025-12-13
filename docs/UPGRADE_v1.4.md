# Arboris v1.4 升級說明（Dramatic Graph + Deep Plot Engine）

## 1. 資料庫變更

| 模組 | 內容 | 位置 |
| --- | --- | --- |
| DramaticGraph | 新增 `relation_edges` 表，記錄角色關係邊（情感/衝突/義務/權力/秘密/生存，強度 -10~+10） | `backend/scripts/migrate_v14.py` |
| DeepPlotGraph | 新增 `plot_nodes`, `plot_edges`（事件因果圖），`storyline_map`（A/B/C/Shadow 對應） | 同上 |

- 執行 `python backend/scripts/migrate_v14.py` 建立表。  
  - 回滾：`python backend/scripts/migrate_v14.py --rollback`。

## 2. 後端

- 新增模型：`app/models/dramatic_plot.py`，已註冊到 `models/__init__.py`。  
- 服務骨架：`relationship_extraction_service.py`、`plot_structure_service.py`、`dramatic_graph_service.py`、`plot_graph_service.py`、`mapping_engine.py`。  
- 路由：`/api/relations/graph`、`/api/plot/graph`（查詢）；`/api/relations/import`、`/api/plot/import`（手動寫入，暫用占位寫庫）。

## 3. 前端

- 尚未新增 Viewer，需後續補 `RelationshipGraphView` / `PlotStructureView` 對應 API。

## 4. 驗證

1. 跑 `migrate_v14` 確保表建好。  
2. 後端寫作流程（Orchestrator）會以規則占位抽取句子生成關係/劇情節點並寫入，前端 Viewer 可直接看到。  
3. 手動寫入：
   - `/api/relations/import` body: `{"relations": [RelationEdgeCreate, ...]}`
   - `/api/plot/import` body: `{"nodes": [...], "edges": [...], "storylines": [...]}`（皆可為空陣列）
   查詢：`GET /api/relations/graph`、`GET /api/plot/graph`。
