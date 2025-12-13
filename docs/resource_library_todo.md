# Resource Library / Import TODO

## 後端
- [ ] ResourceSelector API：若需列出專案列表或批次關聯端點，補充後端接口。
- [ ] NovelImportService 支援背景任務與狀態輪詢 WebSocket（可選）。

## 前端
- [ ] 世界觀卡片加入更多欄位（派系、魔法體系）。
- [ ] 實作 ResourceSelector 彈窗，支援多選並調用 `linkToProject`。
- [ ] 導入結果的「直接加入專案」流程。
- [ ] CharacterEditor/WorldSettingEditor 改為彈窗組件並支援富文本（可選）。

## 測試
- [ ] ResourceLibrary store 單元測試（mock API）。
- [ ] NovelImport store + 導入頁面 E2E。
- [ ] pytest + FastAPI async fixtures：覆蓋 ResourceLibraryService、NovelImportService、FileProcessorService。
- [ ] 前端 vitest 配置，驗證 Pinia store 與 ResourceSelector 行為。
- [ ] Cypress E2E：檔案上傳→AI 拆解→保存/引用→專案檢查。
