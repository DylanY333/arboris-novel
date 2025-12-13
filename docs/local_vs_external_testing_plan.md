# 本地模型 vs. 外部模型測試方案

本文檔擴充既有《testing_plan.md》，聚焦 LLM / 嵌入 / 重排序在「本地」與「外部」兩條路徑的測試與驗證。

---

## 1. 測試維度矩陣

| 流程 | 本地模型路徑 | 外部模型路徑 |
| --- | --- | --- |
| **模型配置** | `EMBEDDING_PROVIDER=bge_local` <br /> `LOCAL_EMBEDDING_MODEL=/path/to/bge-small-zh-v1.5` <br /> `RERANK_PROVIDER=local_bge` <br /> `RERANK_MODEL=/path/to/bge-reranker-base` <br />（可選）本地 LLM API | `EMBEDDING_PROVIDER=openai/deepseek/...` <br /> `EMBEDDING_BASE_URL` + `EMBEDDING_API_KEY` <br /> `EMBEDDING_MODEL=text-embedding-3-large/...` <br /> `RERANK_PROVIDER=system` or 其他外部方案 |
| **導入流程** | 解析後切段 → 呼叫本地模型 → 寫入 `extraction_result` → 建立資源庫/向量資料 | 解析後切段 → 呼叫對應外部 API → 寫入 `extraction_result` → 建立資源庫/向量資料 |
| **資源庫保存** | 驗證 `global_characters`、`global_world_settings` 資料結構；檢查引用/複製行為 | 同上，需額外檢查 API rate limit 或錯誤回應處理 |
| **檢索/重排序** | 向量生成走本地 bge；`RerankService` 使用 FlagEmbedding <br /> 驗證 CPU/GPU 模式 | 向量生成走外部 API；若未設 rerank，允許 fallback；評估速率限制與錯誤回報 |
| **UI 互動** | `LLMSettings` 預設本地；導入頁顯示本地模式提示；拆解結果可保存 | `LLMSettings` 切換外部 provider；導入頁提示剩餘配額/Key 狀態；拆解結果可保存 |

---

## 2. 後端測試計劃

### 2.1 單元與服務測試（pytest）

| 類別 | 範例測試 | 驗證點 |
| --- | --- | --- |
| 嵌入配置解析 | `test_resolve_embedding_config_local` | `LLMService._resolve_embedding_config` 回傳 `provider=bge_local`、模型路徑存在、無需 API key |
| | `test_resolve_embedding_config_openai` | 解析 base_url / model / key，缺一即報錯資訊 |
| 嵌入測試 API | `test_test_embedding_connection_local` | mock `_embed_with_local_bge`，確認成功訊息與維度 |
| | `test_test_embedding_connection_external_rate_limit` | 模擬 429，檢查錯誤訊息與重試策略 |
| 重排序 | `test_rerank_service_local_cache` | 本地模型載入成功、重排結果排序正確 |
| | `test_rerank_service_no_dependency` | 缺少 FlagEmbedding 時回傳 fallback 並記錄 log |
| 導入流程 | `test_novel_import_local` | 上傳文本 → 成功拆解 → 結果寫入 → 角色/世界觀落庫 |
| | `test_novel_import_external_timeout` | 模擬外部超時 → 任務狀態 `failed` → UI 應提示重試 |

### 2.2 整合測試

建立 `tests/flows/test_import_local.py`、`tests/flows/test_import_external.py`：
1. 利用 pytest fixture 載入對應 `.env.test`（local / external）；mock 外部 API 或使用 sandbox key。
2. 執行完整導入流程（service 層或 API 層）。
3. 檢查資料庫：
   - `novel_imports`：狀態、結果 JSON。
   - `global_characters` / `global_world_settings`：筆數與欄位內容。
   - `project_resource_links`：引用/複製模式。
4. 驗證向量產生與 `chapter_context_service` 重排序結果。

---

## 3. 前端測試計劃

### 3.1 單元/整合（Vitest）

| 模塊 | 測試內容 |
| --- | --- |
| `LLMSettings.vue` | 切換本地/外部選項時預設值是否正確、測試按鈕回傳訊息是否渲染、刪除設定後回復本地預設 |
| `NovelImport.vue` | 在 store 模擬本地與外部成功/失敗回應：顯示進度、錯誤提示、重試、結果保存 |
| `ResourceSelector.vue` | 加入引用與複製模式，檢查在不同配置下仍能抓取資料 |

建議於 `tests/unit` 內將本地/外部區分為兩組 snapshot 或行為測試。

### 3.2 E2E（Playwright/Cypress）

使用兩個環境變數啟動：
```bash
# 本地模式
VITE_TEST_MODE=local npm run dev

# 外部模式（可 mock API）
VITE_TEST_MODE=external npm run dev
```
腳本流程：
1. 登入或繞過登入 → 進入 LLM 設定 → 切換模式 → 保存。
2. 導入測試文件 → 觀察進度 → 成功後保存角色/世界觀 → 確認資源庫 UI。
3. 使用 ResourceSelector 將資源加入專案（引用/複製各一次）。
4. 導入失敗案例：模擬外部 API 429 → UI 顯示錯誤 → 點擊重試成功。

---

## 4. 測試資料與環境

| 類型 | 說明 |
| --- | --- |
| 測試文件 | `tests/fixtures/files/{short.md, medium.txt, long.docx}`，含角色/世界觀資訊。 |
| `.env.test.local` | 指定本地模型路徑、關閉外部 API。 |
| `.env.test.external` | 指定外部 API URL / key（可用 mock server）。 |
| Mock server | `scripts/mock_llm_server.py` or `tests/mocks/external_api.py`，模擬成功/超時/429。 |
| CI 變數 | `HF_HOME`（儲存本地模型）、`OPENAI_API_KEY_TEST` 等。 |

---

## 5. 修復與報告流程

1. 失敗用例建立 Issue 或 TODO，標記「local」或「external」tag，記錄測試輸出與日誌。
2. 修復後於 PR 中附帶 `pytest` 與 `vitest` 執行結果；必要時附上 `docker compose logs` 片段。
3. CI pipeline 增加：
   - `test-local`：載入 `.env.test.local`，跑後端與前端單元測試。
   - `test-external`：載入 `.env.test.external`，外部 API 使用 mock。
   - `test-e2e`（選擇性）：分別用 `local`/`external` 啟動 Playwright/Cypress 冒煙測試。
4. 每周匯總測試狀態到 `docs/testing_summary.md`（可新增），簡述失敗案例與修復狀況。

---

## 6. 後續工作清單

- [ ] 建立 pytest fixture：`local_config`, `external_config`, `mock_llm_responses`。
- [ ] 撰寫 `tests/flows/test_import_local.py`、`tests/flows/test_import_external.py`。
- [ ] 新增 Vitest 測試涵蓋 LLM 設定與導入流程。
- [ ] 於 CI 新增 `test-local` / `test-external` 指令。
- [ ] 若導入任務改為 queue，對應更新測試（模擬 worker 執行結果）。

此方案完成後，即可對本地與外部模型的功能進行分軌測試，並確保修復或優化的效果可量化驗證。  
