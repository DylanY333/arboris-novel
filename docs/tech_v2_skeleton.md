# Arboris v2.0 Skeleton（後端/前端/知識庫）

## 後端骨架
- 模型：`PromptModule`、`WorldbookEntity`、`KnowledgeIndexEntry`
- 服務：`PromptEngineService`、`WorldbookService`、`RagEngineService`、`StoryEngineService`
- 路由：
  - `/api/prompt-modules`（list/get/create/update）
  - `/api/worldbook/entities`（list/get/create/update）
  - `/api/rag/index`（list/create）
  - `/api/story/*`（outline/chapter/polish/worldbuild/brainstorm/eval，占位）
- 腳本：`scripts/ingest_inbox.py`、`scripts/chunk_and_index.py`（皆為占位，輸出空 index）

## 前端骨架
- 新視圖：
  - `PromptLibraryView`：模組列表載入入口
  - `WorldbookManagerView`：世界書節點管理占位
  - `KnowledgeInboxView`：Inbox 說明入口
  - `RAGDebugView`：索引查看占位
  - `StoryEngineView`：大綱/章節入口占位
- 新 stores：`promptModules.ts`、`worldbook.ts`、`rag.ts`、`storyEngine.ts`
- 路由已新增：`/prompt-library`、`/worldbook`、`/knowledge-inbox`、`/rag-debug`、`/story-engine`

## 待接工作
- 將 ingest/分類/嵌入 實作接上 RAG + Prompt 模組管線
- StoryEngine 接入實際 Prompt/RAG/Worldbook + LLM
- 視圖串接後端 API 與實際資料流
