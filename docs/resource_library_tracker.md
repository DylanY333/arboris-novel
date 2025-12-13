# 資源庫 / 導入功能命名與模組對照表

| 模組類型 | 檔案路徑 | 主要類別 / 函式 | 說明 |
| --- | --- | --- | --- |
| DB 遷移 | `backend/app/db/migrations/add_resource_library.sql` | — | 新增 `global_characters`、`global_world_settings`、`project_resource_links`、`novel_imports` |
| ORM 模型 | `backend/app/models/resource_library.py` | `GlobalCharacter`, `GlobalWorldSetting`, `ProjectResourceLink`, `NovelImport` | 對應 4 張新表，提供關聯欄位 |
| ORM 匯出 | `backend/app/models/__init__.py` | `__all__` | 新模型集中匯出，供 Base.metadata 載入 |
| Repository | `backend/app/repositories/resource_library_repository.py` | `ResourceLibraryRepository` | 角色/世界觀 CRUD、專案關聯 |
| 服務 | `backend/app/services/file_processor_service.py` | `FileProcessorService` | 上傳檔案處理（txt/md/docx） |
| 服務 | `backend/app/services/novel_extraction_service.py` | `NovelExtractionService` | AI 拆解流程與多維度提取 |
| 服務 | `backend/app/services/resource_library_service.py` | `ResourceLibraryService` | 角色/世界觀 CRUD 與專案關聯/權限 |
| 服務 | `backend/app/services/novel_import_service.py` | `NovelImportService` | 導入記錄管理與 AI 拆解流程 |
| Schema | `backend/app/schemas/resource_library.py` | `GlobalCharacterCreate` 等 | Pydantic 請求/回應模型與 `ExtractionOptions` |
| API Router | `backend/app/api/routers/import_and_extraction.py` | `/api/import` | 文件上傳、拆解觸發、結果查詢 |
| API Router | `backend/app/api/routers/resource_library.py` | `/api/resources` | 角色/世界觀 CRUD 與專案關聯 |
| Prompt | `backend/prompts/character_extraction.md` | — | 角色提取模版 |
| Prompt | `backend/prompts/world_extraction.md` | — | 世界觀提取模版 |
| 依賴 | `backend/requirements.txt` | — | 新增 `python-docx`, `python-magic`, `aiofiles` |
| 前端 API | `frontend/src/api/import.ts` | `importAPI` | 導入/拆解請求封裝 |
| 前端 API | `frontend/src/api/resourceLibrary.ts` | `resourceLibraryAPI` | 角色/世界觀 CRUD 與專案關聯 |
| 前端 Store | `frontend/src/stores/resourceLibrary.ts` | `useResourceLibraryStore` | 角色/世界觀狀態管理與操作方法 |
| 前端 Store | `frontend/src/stores/novelImport.ts` | `useNovelImportStore` | 導入記錄/上傳流程狀態管理 |
| 前端 View | `frontend/src/views/ResourceLibrary.vue` | `ResourceLibrary` | 資源庫主頁，展示角色/世界觀列表 |
| 前端 View | `frontend/src/views/NovelImport.vue` | `NovelImport` | 小說導入流程與歷史紀錄 |
| 前端 Component | `frontend/src/components/library/CharacterCard.vue` | `CharacterCard` | 角色資源卡片展示與操作 |
| 前端 Component | `frontend/src/components/library/CharacterEditor.vue` | `CharacterEditor` | 角色資訊表單/編輯器 |
| 前端 Component | `frontend/src/components/library/WorldSettingCard.vue` | `WorldSettingCard` | 世界觀卡片展示 |
| 前端 Component | `frontend/src/components/library/WorldSettingEditor.vue` | `WorldSettingEditor` | 世界觀表單/編輯器 |
| TODO | `docs/resource_library_todo.md` | — | 後續任務清單與測試計畫 |

> 後續新增的 API 路由、前端組件、Pinia store 等，請將檔名與對應職責補入此表，確保前後命名一致。
