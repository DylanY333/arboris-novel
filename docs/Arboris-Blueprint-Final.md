# Arboris‑Novel 最終整合藍圖（v1.2 + v1.3 + v1.4）

> 總控索引，告訴開發者去哪裡讀細節，以及三個版本如何串成單一系統。  
> 詳細規格請對照各分藍圖原檔：
> - `Arboris-Novel 系列完整系統藍圖（v1.2 + v1.3）`
> - `Arboris-Novel v1.3 Inspiration Hub Extension`
> - `Arboris-Novel v1.4 DramaticGraph-PlotEngine Blueprint`

## 0. 三層藍圖
1. **Core System v1.2**：主系統、上下文治理、Orchestrator/ResourceBinder/ModelCouncil/TokenMeter。
2. **Inspiration Hub v1.3**：靈感生成、創意圖譜、創意評估，與資源庫/寫作整合。
3. **Dramatic & Plot Engine v1.4**：角色關係網、劇情結構（八序列、多線）、DramaticGraph/Deep Plot Graph。

## 1. v1.2 核心重點
- 技術：FastAPI + SQLAlchemy + asyncio worker；Vue3 + Pinia + Tailwind。
- 模組：NovelImport、MaterialLibrary、BatchJobs、ResourceLibrary、WritingDesk。
- 新增能力：OrchestratorAgent、ResourceBinderAgent、ModelCouncil、TokenMeter、Context Discipline Kit（MMR/SCQA/錨點/層級摘要/slotting）。
- 路由待檢：`/api/orchestrator/write`、`/api/resource_binder/plan`、`/api/council/*`、`/api/tokens/usage`、`/api/context/packet`、`/api/writer/contract`。

## 2. v1.3 Inspiration Hub
- 目標：把資源庫升級為共創平台。
- 服務：InspirationEngine（seed→草案）、CreativeGraphService（節點/邊）、IdeaEvaluator（novelty/consistency/coherence/usability）。
- 前端：InspirationView（輸入/卡片瀑布流/分支樹/關聯圖/評分雷達）。
- 整合：ResourceBinder可用creative_nodes；Orchestrator有Inspiration Mode；ModelCouncil可審創世提案；TokenMeter有靈感配額/降級。
- Schema：`creative_nodes`, `creative_edges`, `idea_evaluations`，`resource_plans.creative_refs_json`。
- 路由：`/api/inspiration/generate|branch|evaluate`，`/api/creative/graph|link|adopt`。

## 3. v1.4 Dramatic & Plot Engine
- 目標：角色關係 + 劇情因果/八序列，多線並行。
- 服務：relationship_extraction_service, dramatic_graph_service, plot_structure_service, plot_graph_service, mapping_engine。
- Schema：`relation_edges`, `plot_nodes`, `plot_edges`, `storyline_map`（可選）。
- 前端：RelationshipGraphView、PlotStructureView（基礎表格/力導圖可作 MVP）。
- Writer流程：完章 → 更新 DramaticGraph + PlotGraph → Evaluation 檢查 OOC/一致性。

## 4. 流水線整合
1. 導入參考小說 → v1.4 抽關係/劇情 → v1.3 Inspiration 生成變體 → 寫入 v1.2 資源庫 → Orchestrator 寫你自己的小說 → Evaluation/ModelCouncil 守護品質。
2. 寫作迭代：章節完成後寫回 DramaticGraph/PlotGraph/PersonaState，下一章取用更新後的上下文。

## 5. Roadmap（實作優先）
- **M1：v1.2**：schema（council_logs/token_usage/persona_states/resource_plans）、services（orchestrator/resource_binder/model_council/token_meter）、前端（CouncilPanel/TokenDashboard/ResourcePlanner）、測試。
- **M2：v1.3**：schema（creative_*）、services（inspiration_engine/creative_graph/idea_evaluator）、前端（InspirationView）、整合 ResourceBinder/Orchestrator。
- **M3：v1.4**：schema（relation_edges/plot_nodes/plot_edges/storyline_map）、services（relationship/plot/dramatic/graph/mapping_engine）、前端（關係/劇情 Viewer）、Writer 回寫。

## 6. DB / API / 前端防漏 Checklist
- DB migration 就緒且 ORM 同步；新表允許 NULL/預設值避免資料丟失。
- Service 有檔案+簽名+測試 stub；Router 掛載且帶權限檢查。
- API client（frontend `api/*.ts`）對應；Pinia store 有 actions/loading/error。
- View 有基本 UI、Loading/Error；Logs/Tracing 有關鍵 span；Docs/UPGRADE 記錄更新與指令。

## 7. 觀測與回滾
- Tracing span：`orchestrator.run`, `council.run`, `inspiration.generate`, `dramatic_graph.update`, `plot_graph.update`, `resource_plan.generate` 等。
- 指標：p95 latency、cost_per_kwords、council_decision_rate、drift_score_p95。
- 回滾：DB migration 可逆，Prompt/patch/persona_states 需 patch_log，可依 timestamp 回滾；新頁可先 hidden/alpha。

## 8. 後續行動建議
- 依本檔拆成 issue：每個 service/store/view/schema 為一張卡，對照 M1→M2→M3。
- 先生成 service skeleton + router + API client + store + view 骨架，再逐步填實作與測試。
- 每完成一里程碑，用 Checklist 自查：DB→後端→前端→測試→觀測。
