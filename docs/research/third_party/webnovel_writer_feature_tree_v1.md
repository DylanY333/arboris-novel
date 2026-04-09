# Novel Writer Pipeline 功能樹狀圖 v1

## 1. 功能樹（文字版）
- Writer Pipeline System
  - A. 任務入口層
    - A1. 章節任務建立
    - A2. 模式選擇（standard/fast/resume）
    - A3. 任務追蹤與狀態查詢
  - B. 流水線編排層
    - B1. 步驟狀態機（step/owner/heartbeat）
    - B2. Checkpoint 與 Resume
    - B3. 失敗路由與重試策略
  - C. 上下文與檢索層
    - C1. 大綱/記憶/近期章節上下文彙整
    - C2. 檢索策略（hybrid/bm25）
    - C3. 外部依賴健康檢測與降級
  - D. 生成與審查層
    - D1. 章節草稿生成
    - D2. Evaluator 多維審查
    - D3. 修訂回合控制
  - E. 記憶與資料層
    - E1. NovelMemory 寫入
    - E2. 狀態變更回執（before/after hash）
    - E3. 回滾與恢復令牌
    - E4. 狀態/索引/向量一致性對賬
  - F. 運維與治理層
    - F1. 索引重建與向量重建
    - F2. 健康報告與審計事件
    - F3. 依賴溯源證據闸門
    - F4. SBOM 基線闸門
    - F5. Fail-closed 失敗回執

## 2. 功能樹（Mermaid）
```mermaid
flowchart TB
  ROOT["Writer Pipeline System"]

  ROOT --> A["A 任務入口層"]
  A --> A1["A1 章節任務建立"]
  A --> A2["A2 模式選擇"]
  A --> A3["A3 任務追蹤"]

  ROOT --> B["B 流水線編排層"]
  B --> B1["B1 步驟狀態機"]
  B --> B2["B2 Checkpoint/Resume"]
  B --> B3["B3 失敗路由/重試"]

  ROOT --> C["C 上下文與檢索層"]
  C --> C1["C1 上下文彙整"]
  C --> C2["C2 檢索策略"]
  C --> C3["C3 健康檢測/降級"]

  ROOT --> D["D 生成與審查層"]
  D --> D1["D1 草稿生成"]
  D --> D2["D2 多維審查"]
  D --> D3["D3 修訂控制"]

  ROOT --> E["E 記憶與資料層"]
  E --> E1["E1 記憶寫入"]
  E --> E2["E2 變更回執"]
  E --> E3["E3 回滾機制"]
  E --> E4["E4 一致性對賬"]

  ROOT --> F["F 運維與治理層"]
  F --> F1["F1 重建工具"]
  F --> F2["F2 健康與審計"]
  F --> F3["F3 溯源闸門"]
  F --> F4["F4 SBOM 闸門"]
  F --> F5["F5 Fail-closed 回執"]
```

## 3. P0 最小可落地子樹
- A1 章節任務建立
- B1 步驟狀態機
- B2 Checkpoint/Resume
- C2 檢索策略（含基本降級）
- E2 狀態變更回執
- F3 依賴溯源證據闸門
- F4 SBOM 基線闸門
