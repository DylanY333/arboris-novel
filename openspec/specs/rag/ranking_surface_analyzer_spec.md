# Ranking Surface Analyzer Specification v1 (NS-RAG-012-C)

## 1. Purpose and Scope
- 定義 Search Trace Debug v3 的 Ranking Surface Analyzer，專注於向量/關鍵字/混合 (alpha/beta) 打分面與排名位移追蹤，以支援 Orchestrator v3 explainability 與 Debug UI。
- 僅規範分析/視覺化層，不修改 ranking 實作（NS-RAG-046）或 RAG pipeline 行為。

## 2. Inputs and Outputs
- Inputs: 查詢（含擴展與 enrichment 狀態）、候選文件集（含向量相似度、關鍵字匹配分與元資料）、混合權重 sweep 配置、排名前後狀態（before/after enrichment）。
- Outputs: score surface samples（vector / keyword / hybrid alpha-beta）、ranking_movement traces（per-document position/score deltas）、query-level 可視化資料（曲面切片、top-k movement），corpus-level 分佈/穩定度匯總。

## 3. Score Surface Sampling (Spec-only)
- Vector score surface: 對固定候選集合，沿查詢向量方向/角度或溫度采樣相似度梯度，生成 1D/2D slice（例如 cos θ vs score）。
- Keyword score surface: 對關鍵詞權重、布林/短語/鄰近匹配閾值進行掃描，生成分數曲線與命中密度。
- Hybrid score surface: alpha（向量權重）/beta（關鍵詞權重）於配置範圍內網格掃描，計算 hybrid_score = alpha*vector + beta*keyword（可正規化），生成面圖與等高線。

## 4. Ranking Movement Trace
- 為 before/after enrichment（含 query rewrite、template tags、context hints）記錄每個候選的排名、分數、貢獻拆解（vector/keyword/hybrid 分量），標記位移 direction（up/down/static）與 magnitude。
- 支援 top-k trajectory（排名序列隨 sweep 或 processing stage 的折線）與 aggregate stability（移動分布、swap count）。

## 5. Visualization Modes and API Schema
- Query-level: 曲面切片（單查詢 alpha/beta heatmap、keyword threshold vs recall/precision proxy）、top-k movement 條帶圖與 delta annotations。
- Corpus-level: 匯總多查詢的穩定度直方圖、swap density、alpha/beta 平均最佳區域、面分布的變異性。
- API output schema（Spec layer，JSON）:
```json
{
  "query_id": "q-uuid",
  "query_text": "string",
  "stage": "before|after",
  "surfaces": {
    "vector": [{"param": "angle_deg|temp", "points": [{"x": 0.1, "score": 0.82}]}],
    "keyword": [{"param": "kw_weight|threshold", "points": [{"x": 0.3, "score": 0.47, "hit_ratio": 0.6}]}],
    "hybrid": [{"alpha": 0.6, "beta": 0.4, "scores": [{"doc_id": "d1", "score": 0.71}]}]
  },
  "ranking_trace": [
    {
      "doc_id": "d1",
      "rank_before": 5,
      "rank_after": 2,
      "score_before": {"vector": 0.62, "keyword": 0.24, "hybrid": 0.46},
      "score_after": {"vector": 0.70, "keyword": 0.35, "hybrid": 0.58},
      "movement": {"direction": "up", "delta_rank": 3, "delta_score": 0.12}
    }
  ],
  "aggregates": {
    "stability_index": 0.74,
    "swap_count": 12,
    "alpha_beta_optima": [{"alpha": 0.7, "beta": 0.3, "metric": "hit@k"}]
  }
}
```

## ADDED Requirements

### Requirement: RankingSurface-VectorKeywordSampling
Analyzer MUST generate vector 和 keyword score surfaces via parameter sweeps（角度/溫度、keyword 權重/閾值），在固定候選集上輸出可視化友好的切片（curve 或 heatmap-ready points）並保留 sampling 配置。

#### Scenario: Vector and keyword slices are produced
- **WHEN** Debug UI 請求對某查詢的 vector 角度與 keyword 權重各自掃描
- **THEN** Analyzer SHALL 返回兩組切片：向量角度→分數的點序列與 keyword 權重→分數/命中比例的點序列，並附上使用的 sweep 範圍與步長

### Requirement: RankingSurface-HybridAlphaBetaSweep
Analyzer MUST 支援 alpha/beta 網格掃描（或序列掃描），計算 hybrid_score = alpha*vector + beta*keyword（含正規化策略標記），輸出 heatmap-ready 面資料與最佳 alpha/beta 區域摘要。

#### Scenario: Hybrid sweep highlights optimal band
- **WHEN** alpha∈[0,1]、beta∈[0,1] 以 0.1 步長掃描
- **THEN** Analyzer SHALL 返回每個 (alpha,beta) 下的 top-k 分數與命中度，並標註 hit@k 最佳的 alpha/beta 區段供 UI 高亮

### Requirement: RankingSurface-RankingMovementTrace
Analyzer MUST 產出 before/after enrichment 的 ranking_movement trace，對每個 doc 記錄 rank_before/after、score_before/after（拆解 vector/keyword/hybrid 分量）、delta_rank/score 與移動方向，並可導出 top-k trajectory 序列。

#### Scenario: Movement trace flags upward swaps
- **WHEN** enrichment 使某 doc 從 rank 8 上升到 rank 3，且 hybrid 分數增加 0.15
- **THEN** trace SHALL 記錄 rank_before=8、rank_after=3、delta_rank=5、delta_score=0.15、direction=up，並包含 vector/keyword 分量變化供查詢原因

### Requirement: RankingSurface-VisualizationModes
Analyzer MUST 支援 query-level 與 corpus-level 視覺化：前者提供單查詢曲面切片、heatmap、top-k movement 條帶；後者提供 stability/swap 直方圖、alpha/beta 最佳區域分布與面變異度。

#### Scenario: Corpus summary highlights unstable queries
- **WHEN** 對一批查詢計算 movement traces 與 alpha/beta 最佳值
- **THEN** Analyzer SHALL 生成 corpus-level 指標（stability_index 分布、swap_count 直方圖、最佳 alpha/beta 聚集區），並標記最不穩定的查詢列表給 Debug UI

### Requirement: RankingSurface-APISchema
Analyzer MUST 輸出 JSON 結構包含 query_id、stage、surfaces{vector|keyword|hybrid}、ranking_trace[]、aggregates（stability/swap/alpha-beta-optima），字段需帶齊 sweep 配置與單位以利 Debug UI 重建視覺化。

#### Scenario: API response reconstructs surfaces
- **WHEN** 客戶端呼叫 Analyzer API 要求 before/after 曲面與移動資料
- **THEN** 回應 SHALL 符合定義的 schema，包含 sweep 範圍、每個 surface 的點列、per-doc ranking_trace 與 aggregates，使 UI 能直接繪製 heatmap 與 movement 條帶

## Builder Task Summary
- 定義向量/關鍵字/混合(alpha/beta) score surface 的采樣規則、切片與 heatmap 資料格式。
- 設計 ranking_movement trace 的欄位（rank/score before-after、分量拆解、delta）與 top-k trajectory 支援。
- 指定 query-level 與 corpus-level 視覺化需求，含 stability/swap 指標與 alpha/beta 最佳區域摘要。
- 制定 Analyzer API JSON schema，涵蓋 surfaces、ranking_trace、aggregates 與 sweep 配置，供 Orchestrator v3 Debug UI 使用。
