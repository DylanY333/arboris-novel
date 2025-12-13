# 自動測試計畫（Resource Library / Novel Import）

## 後端（pytest + pytest-asyncio）
| 套件/設定 | 說明 |
| --- | --- |
| `pytest`、`pytest-asyncio` | 非同步測試框架，已在 `pytest.ini` 啟用 `asyncio_mode=auto` |
| `backend/tests/conftest.py` | 建立 in-memory SQLite 引擎與 `AsyncSession` fixture，供服務層測試使用 |
| 目標測試模組 | `ResourceLibraryService`、`ResourceLibraryRepository`、`NovelImportService`、`FileProcessorService`、`NovelExtractionService` |

建議案例：
1. `ResourceLibraryService`：CRUD、權限（非擁有者 403）、link/unlink copy/reference 模式。
2. `NovelImportService`：上傳 TXT/Docx、auto_extract 流程（mock `extract_novel_elements`）、拒絕空內容與非擁有者存取。
3. `FileProcessorService`：txt/md/docx 解析與大檔案限制。
4. `NovelExtractionService`：自訂維度、Prompt fallback、LLM 失敗處理（mock LLMService）。

> 測試檔命名 `test_*.py`，放在 `backend/tests/`。

## 前端單元測試（Vitest）
| 項目 | 說明 |
| --- | --- |
| 套件 | `vitest`, `@vitest/coverage-v8`, `jsdom`, `@vue/test-utils`, `@testing-library/vue`（可選） |
| 設定 | 新增 `vitest.config.ts`，沿用 `vite.config.ts` 並設定 `test.environment = 'jsdom'` |
| 範圍 | Pinia store（`useResourceLibraryStore`, `useNovelImportStore`）、`ResourceSelector.vue`（專案載入、錯誤狀態、批量選取） |

建議腳本（package.json）：
```jsonc
"scripts": {
  "test:unit": "vitest run",
  "test:unit:watch": "vitest"
}
```

## 前端 E2E（Cypress）
| 項目 | 說明 |
| --- | --- |
| 套件 | `cypress`, `@testing-library/cypress`（可選） |
| 設定 | `cypress.config.ts` 指向開發伺服器（預設 `http://localhost:5173`），可利用 `npm run dev` 搭配 `start-server-and-test` |
| 範圍 | 導入流程（上傳→拆解→保存/引用→專案），資源庫 CRUD、ResourceSelector 連線 |

建議腳本：
```jsonc
"scripts": {
  "test:e2e": "cypress run",
  "test:e2e:open": "cypress open"
}
```

## 持續整合建議
1. 在 CI（GitHub Actions 等）中新增兩個工作：`backend-tests`（安裝 `pytest` 依賴後執行）與 `frontend-tests`（Node LTS + `npm run test:unit`）。  
2. E2E 可於 nightly 或 release 前執行，避免大幅增加 Pipeline 時間。  
3. 所有測試共用的測試資料可集中在 `backend/tests/fixtures/` 或 `frontend/tests/mocks/`，減少重複樣板。

> 針對「本地模型 vs. 外部模型」的詳細測試矩陣與工作項目，請參考 `docs/local_vs_external_testing_plan.md`。
